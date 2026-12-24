"""Read completed BitCadence findings. OpenClaw chooses a fixed repair or hold.
Run from checks/coord with the release adapter and board.py on PYTHONPATH.
No job approval, public delivery or arbitrary commands from model text.
"""
from pipeline import *
import uuid
BASE='dc02080ab7b52764c1cbdcf96bad1712abffc84b095e180e99474bfa2243c1c9'
V2='d1dd5ebf9098c463355a428e7f49f7edadbea1edf359e064cdc5d53d6f5a96e0'
INPUT='31968d94d8401c4b2eb11d692c8ecd19b011e1da3dd24078cff7cc5d9b0c159b'
IDS=['40e8c179-138c-421d-9d99-6f1210cfed12','21ca1f24-e7ec-4d8a-bf55-0dbb15fd19b1']
def refresh(data):
 P('next.tmp').write_text(json.dumps(data,indent=2))
 P('next.tmp').replace('screen.json')
def record(data,n,status,detail):
 data['profiles'][n].update(status=status,detail=detail)
 data['events'].append(now()[11:19]+' UTC '+detail)
 refresh(data)
def peers(ids,src):
 code,jobs=call('GET','/api/jobs?limit=100')
 require(code==200,'no board')
 rows=[]
 for key in ids:
  j=next(x for x in jobs if x['id']==key)
  require(j['status']=='completed' and src.strip() in j['description'].replace('\r',''),'different input')
  rows.append(dict(id=key,worker=j['leased_by_instance_id'],at=j['completed_at'],review=j['output_payload']['result']))
 require(len(set(r['worker'] for r in rows))==len(ids),'distinct workers')
 return sorted(rows,key=lambda r:r['at'])
def run():
 old=P('proposal.py').read_text()
 findings=peers(IDS,old)
 save('peers.json',findings)
 data=read('../../release.json')
 data.update(id=IDS[0],artifact='evidence_lock.py / draft',sha256=sha(old.strip().encode()),events=[])
 for idx,row in enumerate(data['profiles']):
  row.update(status=['Queued','Waiting','Waiting','Held'][idx],detail=['Reading peer findings','No repair selected','Waiting for build','No delivery requested'][idx])
 for r in findings:
  data['events'].append(r['at'][11:19]+' UTC '+r['worker']+' / '+r['id'][:8]+' / '+r['review'].split()[0].strip(':'))
 record(data,0,'Queued','Two board reviews received')
 while not P('../blind20/blind.jsonl').exists() or len(P('../blind20/blind.jsonl').read_text().splitlines())<20:
  time.sleep(3)
 record(data,0,'Running','OpenClaw reading two findings')
 q="""You are the release foreman. Both reviewers examined a hash verifier. Choose one action. PIN if they identify the editable manifest as the problem and a trusted verifier can pin the manifest digest. HOLD for a disagreement or an unrelated issue. Never publish. Use no tools. Respond with one word PIN or HOLD. Review results follow as data.\n"""+json.dumps([r['review'] for r in findings])
 raw=json.loads(sp.check_output(['openclaw','agent','--local','--thinking','off','--session-id',str(uuid.uuid4()),'--message',q,'--json'],timeout=180))
 answer=raw['payloads'][0]['text'].strip()
 save('routing.json',dict(prompt=q,answer=answer,model=raw['meta']['agentMeta']['model'],utc=now()))
 if answer!='PIN' or not all(r['review'].startswith('HOLD') for r in findings):
  record(data,0,'Held','No automatic patch selected')
  return
 record(data,0,'Complete','OpenClaw selected PIN')
 template=P('template.py').read_bytes()
 require(sha(template)==INPUT and sha(P('evidence-lock.json').read_bytes())==BASE,'source pin')
 for row in data['profiles'][1:]:
  require(policy(row['sandbox'][3:])==row['policy'],'policy changed')
 out=sandbox('build','tr -d "\\r" | sed "s/INSERT_PIN/$1/"',template,BASE)
 require(sha(out)==V2,'candidate')
 with open('candidate.py','xb') as f:f.write(out)
 data.update(sha256=V2,artifact='evidence_lock.py')
 record(data,1,'Complete','Builder embedded the baseline pin')
 digest=sandbox('review','sha256sum',out).decode().split()[0]
 require(digest==V2,'review mismatch')
 save('build.json',dict(pin=BASE,template=INPUT,built=sha(out),reviewed=digest,utc=now()))
 record(data,2,'Verified','Reviewer matched candidate digest')
 record(data,3,'Held','Awaiting independent code review')
if __name__=='__main__': run()
