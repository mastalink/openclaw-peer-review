from coordinate import *
import sys
V3='e6145bec19723f178d8e52f53fedb6180c0ec9ccbdea714a770a4856376e2590'
def rebuild():
 rows=read('final.json')
 require({r['review'].split()[0] for r in rows}=={'HOLD','PASS'},'split verdict')
 data=read('screen.json')
 data['events']=data['events'][-3:]
 data['profiles'][0].update(status='Held',detail='Split verdict on v2')
 record(data,1,'Running','Codex requested isolated CLI build')
 raw=P('v3.template').read_bytes()
 for row in data['profiles'][1:]:
  require(policy(row['sandbox'][3:])==row['policy'],'policy')
 require(sha(raw.replace(b'INSERT_PIN',BASE.encode()))==V3,'template')
 out=sandbox('build','sed "s/INSERT_PIN/$1/"',raw,BASE)
 require(sha(out)==V3,'build')
 with open('v3.py','xb') as f:f.write(out)
 data.update(sha256=V3,artifact='evidence_lock.py / v3')
 record(data,1,'Complete','Builder created standalone verifier')
 reviewed=sandbox('review','sha256sum',out).decode().split()[0]
 require(reviewed==V3,'review')
 save('v3-build.json',dict(pin=BASE,template=sha(raw),built=sha(out),reviewed=reviewed,utc=now()))
 record(data,2,'Verified','Reviewer matched v3 digest')
 record(data,3,'Held','Waiting on two v3 reviews')
def recheck(ids):
 data=read('screen.json')
 src=P('v3.py').read_text()
 require(sha(src.encode())==V3==data['sha256'],'release')
 rows=peers(ids,src)
 for r in rows:
  verdict=r['review'].split()[0].rstrip(':.').upper()
  require(verdict in ('PASS','HOLD'),'verdict')
  data['events'].append(r['at'][11:19]+' UTC '+r['worker']+' / '+r['id'][:8]+' / '+verdict)
 save('v3-reviews.json',rows)
 passed=all(r['review'].upper().startswith('PASS') for r in rows)
 record(data,3,'Held','Peer checks passed • no delivery' if passed else 'Further changes requested')
if __name__=='__main__':
 if len(sys.argv)==1:rebuild()
 else:recheck(sys.argv[1:])
