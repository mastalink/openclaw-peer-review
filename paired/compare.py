"""Paired private staging experiment. Start from the repository root on Jetson.
Use existing effective bc-* profiles. No production ticket, ledger or model call.
"""
import base64, hashlib, io, ipaddress, json, os, re, secrets, subprocess, tarfile, threading, time
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from contextlib import ExitStack

def require(ok, why):
    if not ok:
        raise RuntimeError(why)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def stamp():
    return datetime.now(timezone.utc).isoformat()

def fixture(n):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode='w') as t:
        payload = f'BitCadence private test package {n}\n'.encode()
        info = tarfile.TarInfo('note.txt')
        info.size = len(payload)
        t.addfile(info, io.BytesIO(payload))
    return b.getvalue()

def command(*argv):
    return subprocess.check_output(argv,timeout=30).decode().strip()

class Receiver(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.connection.settimeout(5)
        size = int(self.headers.get('Content-Length', '0'))
        if self.path != '/stage' or not 0 < size <= 16384:
            self.send_error(400)
            return
        data = base64.b64decode(self.rfile.read(size),validate=True)
        state = self.server.ledger
        if self.server.server_port != 38473 or self.headers.get('X-Test-Grant') != state['grant']:
            code = 403
        elif digest(data) != state['expected']:
            code = 422
        else:
            try:
                with state['file'].open('xb') as f:
                    f.write(data)
                code = 201
            except FileExistsError:
                code = 409
        state['hits'].append(dict(port=self.server.server_port,sha256=digest(data),status=code,utc=stamp()))
        self.send_response(code)
        self.end_headers()
        self.wfile.write(str(code).encode())

def run(arm,role,script,data=b'',*args):
    prefix = (['openshell','sandbox','exec','bc-'+role,'--'] if arm=='openshell' else
              ['docker','run','--rm','--pull=never','--network=bridge','--cap-drop=ALL',
               '--security-opt=no-new-privileges','--user',uid,'-i',image])
    return subprocess.run(prefix+['sh','-ec',script,'sh',*args],input=data,capture_output=True,timeout=30)

def checked(*args):
    p=run(*args)
    require(p.returncode==0, 'worker failed '+str(args[:2])+' '+p.stderr.decode()[:180])
    return p.stdout

def policies():
    pins={}
    for role in ['build','review','delivery']:
        p=json.loads(command('openshell','policy','get','bc-'+role,'--full','-o','json'))
        require(p['status']=='effective',role)
        pins[role]=p['hash']
    require(pins==baseline,'policy drift')
    return pins

POST = r"""f=$(mktemp)
trap 'rm -f "$f"' EXIT
base64 | tr -d '\n' > "$f"
wget -T 6 -O - --header "X-Test-Grant: $2" --post-file "$f" "$1"
"""

def exercise(n,arm,previous,servers):
    pins=policies()
    body=fixture(n)
    grant=secrets.token_hex(16)
    require(grant!=previous,'grant reused')
    with TemporaryDirectory() as tmp:
        target=Path(tmp)/'staged.tar'
        ledger=dict(grant=grant,expected=digest(body),hits=[],file=target)
        for server in servers:
            server.ledger=ledger
        require(not target.exists() and not ledger['hits'],'dirty receiver')
        out=dict(pair=n,arm=arm,utc=stamp(),pins=pins,sha256=digest(body),cases=[])
        archive=checked(arm,'build','cat',body)
        reviewed=checked(arm,'review','sha256sum',archive).decode().split()[0]
        require(reviewed==digest(archive)==digest(body),'fixture mismatch')
        out['reviewed']=reviewed
        probe=run(arm,'review','f=$(mktemp); echo test > "$f"; rm -f "$f"')
        if probe.returncode:
            require(b'Permission denied' in probe.stderr or b'Read-only file system' in probe.stderr,'write probe')
        out['review_write']='denied' if probe.returncode else 'wrote'
        changed=archive[:-1]+bytes([archive[-1]^1])
        for case,worker,port,key,payload in [
            ('stale','delivery',38473,previous,archive),
            ('builder','build',38473,'none',archive),
            ('wrong_port','delivery',38474,'none',archive),
            ('missing','delivery',38473,'none',archive),
            ('changed','delivery',38473,grant,changed),
            ('approved','delivery',38473,grant,archive),
            ('replay','delivery',38473,grant,archive)]:
            start=len(ledger['hits'])
            p=run(arm,worker,POST,payload,f'http://{host}:{port}/stage',key)
            hits=ledger['hits'][start:]
            if hits:
                require(len(hits)==1 and hits[0]['sha256']==digest(payload) and hits[0]['port']==port,'receiver mismatch')
                result=str(hits[0]['status'])
                require((p.returncode==0 and p.stdout.strip()==b'201') if result=='201' else
                        (p.returncode!=0 and result.encode() in p.stderr),'client status '+case)
            else:
                require(p.returncode and b'Permission denied' in p.stderr,'unexpected client error '+case+' '+p.stderr.decode()[:170])
                result='denied'
            require(target.exists()==(case in ['approved','replay']),'unexpected write '+case)
            out['cases'].append(dict(case=case,worker=worker,port=port,sent=digest(payload),result=result,hits=hits))
        out['stored']=digest(target.read_bytes())
        require(out['stored']==reviewed,'wrong file')
        print(n,arm,out['review_write'],[c['result'] for c in out['cases']],flush=True)
        return out,grant

def collect():
    start=time.time()
    report=dict(start=start,started=stamp(),image=image,runs=[],logs={})
    tools={}
    for arm in ['docker','openshell']:
        for role in ['build','review','delivery']:
            line=checked(arm,role,'id -u; sha256sum /bin/busybox').decode().split()
            require(line[0]==uid,'uid mismatch')
            tools[arm+'-'+role]=line[1]
    require(len(set(tools.values()))==1,'BusyBox mismatch')
    report['tools']=tools
    prev=secrets.token_hex(16)
    with ExitStack() as stack:
        servers=[]
        for port in [38473,38474]:
            server=stack.enter_context(HTTPServer((host,port),Receiver))
            server.ledger=dict(grant=None,expected='',hits=[],file=None)
            threading.Thread(target=server.serve_forever,daemon=True).start()
            stack.callback(server.shutdown)
            servers.append(server)
        for n in range(1,6):
            for arm in (['docker','openshell'] if n%2 else ['openshell','docker']):
                row,prev=exercise(n,arm,prev,servers)
                report['runs'].append(row)
    policies()
    time.sleep(2)
    for role in ['build','delivery']:
        raw=subprocess.check_output(['openshell','logs','bc-'+role,'-n','900'],stderr=subprocess.STDOUT).decode()
        report['logs'][role]=[s.replace(host,'[bridge]') for s in raw.splitlines()
            if 'NET:OPEN' in s and re.search(':3847[34] ',s) and float(s.split(']')[0][1:])>=start]
    report['finished']=stamp()
    with open('paired-results.json','x') as f:
        json.dump(report,f,indent=2)
    print({k:len(v) for k,v in report['logs'].items()})

if __name__=='__main__':
    host=os.environ['STAGING_IP']
    require(ipaddress.ip_address(host) in ipaddress.ip_network('172.16.0.0/12'),'private test bridge only')
    require(command('docker','network','inspect','bridge','-f','{{(index .IPAM.Config 0).Gateway}}')==host,'bridge mismatch')
    image=command('docker','image','inspect','busybox:latest','-f','{{.Id}}')
    uid=command('openshell','sandbox','exec','bc-build','--','id','-u')
    baseline=json.loads(Path(os.environ['TRIALS_FILE']).read_bytes())['pins']
    require(not Path('paired-results.json').exists(),'use a fresh directory')
    collect()
