"""BitCadence workshop profile. Run on Jetson from a fresh private run directory."""
from pathlib import Path
import json, hashlib, subprocess as sp, sys, os, uuid, time, re
from board import call
P=Path
profile=dict(foreman='OpenClaw',priorities=['Resolve both reviews','Bind the exact draft to approval','Keep release local'],executor='OpenShell',sandbox='bc-workshop')
def save(name,obj):
 with open(name,'x') as f: json.dump(obj,f,indent=2)
def jobs():
 s,rows=call('GET','/api/jobs?limit=100')
 if s!=200:raise RuntimeError('Board unavailable')
 return {j['id']:j for j in rows}
def digest(data):return hashlib.sha256(data).hexdigest()
def accepted(rows):
 return len(rows)==2 and len({j['id'] for j in rows})==2 and all(j['status']=='completed' and re.match(r'^PASS\b',j['result']) and not re.search(r'\bHOLD\b',j['result']) for j in rows)
def prepare():
 js=jobs()
 rows=[]
 for name in ['antigravity','second']:
  j=js[P(name).read_text().strip()]
  rows.append(dict(id=j['id'],role=j['target_agent_role'],status=j['status'],result=(j.get('output_payload') or {}).get('result','')))
 print(rows,flush=True)
 if not accepted(rows):raise SystemExit('HELD')
 if not P('review.json').exists():save('review.json',rows)
 elif json.loads(P('review.json').read_text())!=rows:raise SystemExit('Review changed')
 prompt='You are the BitCadence workshop foreman. Priorities in order: '+ '; '.join(profile['priorities'])+'. No tools, no memory, no file actions. Return only one sentence starting with Verify. Tell the editor to verify the hash, one job ID and blocked outbound POST. Peer notes: '+json.dumps([j['result'] for j in rows])
 raw=sp.check_output(['openclaw','agent','--local','--session-id',str(uuid.uuid4()),'--message',prompt,'--json'],timeout=240)
 result=json.loads(raw)
 note=result['payloads'][0]['text'].strip()
 if len(note)>350 or not all(re.search(term,note,re.I) for term in ['hash','job']):raise ValueError(note)
 save('foreman.json',dict(profile=profile,model=result['meta']['agentMeta']['model'],note=note))
 data=(note+'\nPolicy check: verify OpenShell blocked the outbound POST.\n').encode()
 P('draft.txt').write_bytes(data)
 print(note,digest(data))
def request():
 h=digest(P('draft.txt').read_bytes())
 rows=json.loads(P('review.json').read_text())
 if not accepted(rows):raise SystemExit('HELD')
 if P('binding.json').exists():
  old=json.loads(P('binding.json').read_text())
  if old['sha256']!=h:raise SystemExit('CHANGED')
  print('Existing approval request',old['id'])
  return
 try:
  with open('request.lock','x'):pass
 except FileExistsError:raise SystemExit('HELD: request in flight or needs reconciliation')
 msg='Approve build of LOCAL checklist only. No publishing or other actions. Acknowledge this hash only. SHA256 '+h+'\n'+P('draft.txt').read_text()
 s,r=call('POST','/api/jobs',dict(title='Workshop / local checklist '+h[:12],description=msg,input_payload=msg,target_agent_role='antigravity',requires_approval=True,depends_on=[j['id'] for j in rows]))
 j=r.get('job',r)
 save('binding.json',dict(id=j['id'],sha256=h))
 print(j['id'],j['status'])
 if j['status']!='needs_approval':raise SystemExit('HELD')
 status,_=call('POST','/api/jobs/'+j['id']+'/approve',{})
 print('self approval HTTP',status)
 if status!=403:raise RuntimeError('Unexpected scope')
def consume(binding,j,data,ledger):
 if j['id']!=binding['id'] or j['status']!='completed':return 'HELD'
 if digest(data)!=binding['sha256'] or 'SHA256 '+digest(data) not in j['input_payload']:return 'CHANGED'
 try:
  with open(ledger,'x') as f:f.write(digest(data))
 except FileExistsError:return 'REPLAY'
 return 'ACCEPT'
if __name__=='__main__' and sys.argv[1]=='prepare':prepare()
if __name__=='__main__' and sys.argv[1]=='request':request()
