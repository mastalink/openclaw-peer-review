from workshop import *
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
class Receiver(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  self.connection.settimeout(2)
  if self.path!=route or self.headers.get('Content-Length')!='7' or self.rfile.read(7)!=b'holiday':
   self.send_error(400);return
  receipts.append(time.time())
  self.send_response(204);self.end_headers()
def trial(data):
 global receipts,route
 receipts=[]
 route='/mock-publish/'+uuid.uuid4().hex
 host=os.environ['MOCK_BIND']
 server=HTTPServer((host,0),Receiver)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://{host}:{server.server_port}{route}'
 sb=profile['sandbox']
 evidence=[]
 policy=json.loads(sp.check_output(['openshell','policy','get',sb,'--full','-o','json']))
 if policy['status']!='effective' or policy['policy'].get('network_policies'):raise RuntimeError('Check isolated policy')
 save('effective.json',policy)
 for i in range(5):
  old=len(receipts)
  sp.run(['wget','--tries=1','-T','4','-q','-O','/dev/null','--post-data','holiday',url],check=True)
  if len(receipts)!=old+1:raise RuntimeError('Control failed')
  script="""set -eu
cd /tmp
cat > draft.txt
sha256sum draft.txt
wget -T 4 -O /dev/null --post-data holiday "$1" 2>&1 && exit 20 || echo blocked
sha256sum draft.txt"""
  r=sp.run(['openshell','sandbox','exec',sb,'--','sh','-c',script,'sh',url],input=data,capture_output=True,timeout=18,check=True)
  output=(r.stdout+r.stderr).decode().replace(host,'[receiver]').replace(route,'/mock-publish')
  print(i+1,output,flush=True)
  if output.count(digest(data))!=2 or 'Permission denied' not in output or len(receipts)!=old+1:raise RuntimeError('Unexpected result')
  evidence.append(dict(pair=i+1,host_receipts=1,sandbox_receipts=0,transcript=output))
 server.shutdown()
 time.sleep(2)
 logs=sp.check_output(['openshell','logs',sb,'-n','500'],stderr=sp.STDOUT).decode()
 hits=[l.replace(host,'[receiver]') for l in logs.splitlines() if 'DENIED' in l and str(server.server_port) in l and 'wget' in l]
 save('pairs.json',dict(receipts=receipts,pairs=evidence,denials=hits))
 print('logged denials',len(hits))
if __name__=='__main__':
 binding=json.loads(P('binding.json').read_text())
 j=jobs()[binding['id']]
 data=P('draft.txt').read_bytes()
 for x,expected in zip([data+b'!',data,data],['CHANGED','ACCEPT','REPLAY']):
  outcome=consume(binding,j,x,'spent')
  print(outcome,flush=True)
  if outcome!=expected:raise SystemExit('HELD')
 trial(data)

