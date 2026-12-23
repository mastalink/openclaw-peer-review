"""One-shot local receiver for a trusted, isolated Jetson bridge."""
from pipeline import *
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading,base64,ipaddress
host=os.environ["STAGING_IP"]
require(ipaddress.ip_address(host) in ipaddress.ip_network("172.16.0.0/12"),"private staging only")
ticket=read("ticket.json")
digest=ticket["sha256"]
archive=P("workshop.tar").read_bytes()
require(sha(archive)==digest,"local digest")
evidence=[]
enabled=False
class Receiver(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        self.connection.settimeout(8)
        size=int(self.headers.get("Content-Length","0"))
        if self.server.server_port==38474 or self.path!="/stage" or not enabled:
            self.send_error(403);return
        if size!=len(base64.b64encode(archive)):
            self.send_error(400);return
        data=base64.b64decode(self.rfile.read(size),validate=True)
        if sha(data)!=digest:
            self.send_error(422);return
        try:
            with open("staged.tar","xb") as f:f.write(data)
        except FileExistsError:
            self.send_error(409);return
        self.send_response(201);self.end_headers();self.wfile.write(digest.encode())
def post(worker,port,content=b'probe'):
    url='http://'+host+':'+str(port)+'/stage'
    script='''f=$(mktemp); trap 'rm -f "$f"' EXIT
base64 | tr -d '\\n' > "$f"
wget -T 15 -O - --post-file "$f" "$1"'''
    p=sp.run(['openshell','sandbox','exec','bc-'+worker,'--','sh','-ec',script,'sh',url],input=content,capture_output=True,timeout=45)
    err=p.stderr.decode()
    if p.returncode==0 and p.stdout.strip()==digest.encode():return 'STAGED'
    if 'Permission denied' in err:return 'POLICY DENIED'
    for code in ['403','409','422']:
        if ' '+code+' ' in err:return 'HTTP '+code
    raise RuntimeError(err.replace(host,'[bridge]')[:320])
def test(worker,port,expected,content=b'probe'):
    result=post(worker,port,content)
    print(worker,port,result,flush=True)
    require(result==expected,expected)
    evidence.append(dict(at=now(),worker=worker,port=port,result=result))
def scope():
    for row in read('release.json')['profiles'][1:]:
        require(policy(row['sandbox'][3:])==row['policy'],'policy drift')
def run():
    global enabled
    scope()
    test('build',38473,'POLICY DENIED')
    test('delivery',38474,'POLICY DENIED')
    test('delivery',38473,'HTTP 403')
    j=boardjob(ticket['id'])
    require(j['status']=='completed' and j['input_payload']==ticket['request'] and j['depends_on']==[read('plan.json')['review']],'board approval')
    require(digest in j['input_payload'],'digest')
    enabled=True
    test('delivery',38473,'HTTP 422',archive[:-1]+bytes([archive[-1]^1]))
    require(not P('staged.tar').exists(),'mutation')
    test('delivery',38473,'STAGED',archive)
    test('delivery',38473,'HTTP 409',archive)
    require(sha(P('staged.tar').read_bytes())==digest,'received file')
    scope()
    time.sleep(2)
    logs={}
    for name in ['build','delivery','review']:
        raw=sp.check_output(['openshell','logs','bc-'+name,'-n','500'],stderr=sp.STDOUT).decode()
        logs[name]=[line.replace(host,'[bridge]') for line in raw.splitlines() if ('38473' in line or '38474' in line or 'DENIED' in line) and ('ALLOWED' in line or 'DENIED' in line)]
    save('receipts.json',dict(id=j['id'],sha256=digest,size=len(archive),received=sha(P('staged.tar').read_bytes()),tests=evidence,logs=logs))
    emit('Delivery','Staged','Private copy verified • replay refused')
if __name__=='__main__':
    require(not P('staged.tar').exists(),'already staged')
    with HTTPServer((host,38473),Receiver) as stage,HTTPServer((host,38474),Receiver) as mock:
        for service in (stage,mock):threading.Thread(target=service.serve_forever,daemon=True).start()
        run()
