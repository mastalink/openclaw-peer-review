"""Confirm that both reviews used the same source, then check the resulting code."""
from pathlib import Path
from hashlib import sha256
import json,datetime
root=Path(__file__).resolve().parent
def read(n):return json.loads((root/n).read_bytes())
def digest(n):return sha256((root/n).read_bytes()).hexdigest()
def check(v,label):
    if not v:raise SystemExit('FAIL '+label)
def when(x):return datetime.datetime.fromisoformat(x)
before=read('peers.json')
second=read('v2-reviews.json')
third=read('v3-reviews.json')
route=read('routing.json')
check(len({r['id'] for r in before+second+third})==6,'distinct jobs')
for pair,expected in [(before,['HOLD','HOLD']),(second,['HOLD','PASS']),(third,['PASS','PASS'])]:
    check(len(pair)==2 and {r['worker'] for r in pair}=={'antigravity-mac','agy-studio-7'},'reviewer continuity')
    check(sorted(r['review'].split()[0].upper().rstrip(':.') for r in pair)==expected,'verdicts')
check(json.loads(route['prompt'].split('data.\n')[-1])==[r['review'] for r in before],'review inputs')
check(route['answer']=='HOLD','recorded hold')
check(max(when(r['at']) for r in before)<=when(route['utc']),'initial order')
def confirm(name,template,target,prior,pair):
    build=read(name)
    check(prior<=when(build['utc'])<=min(when(r['at']) for r in pair),'build order')
    check(digest(template)==build['template'] and digest('../evidence-lock.json')==build['pin'],'source hashes')
    expected=(root/template).read_bytes().replace(b'\r',b'').replace(b'INSERT_PIN',build['pin'].encode())
    check(sha256(expected).hexdigest()==build['built']==build['reviewed']==digest(target),'built digest')
confirm('build.json','template.py','v2.py',when(route['utc']),second)
confirm('v3-build.json','v3.template','../evidence_lock.py',max(when(r['at']) for r in second),third)
print('PASS 6 job records, recorded foreman input, two builds and reviewed code digests')
