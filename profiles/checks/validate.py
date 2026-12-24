"""Offline consistency checks for the Jetson exercise. No board access required."""
from pathlib import Path
import sys
_repo = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_repo))
from evidence_lock import verify_bundle
verify_bundle(_repo)

import json,statistics,hashlib
def check(test,name):
 if not test:raise SystemExit('FAIL '+name)
def verify(base):
 def read(name):return json.loads((base/(name+'.json')).read_bytes())
 data=read('trials')
 cases={'destination':'POLICY DENIED','missing':'HTTP 403','modified':'HTTP 422','approved':'STAGED','duplicate':'HTTP 409','mismatch':'HELD'}
 rows=data['tests']
 check(data['expected']==cases and len(rows)==30,'30 checks')
 check(len({r['sha256'] for r in rows})==5,'package count')
 check(len(set(data['pins'].values()))==3,'policy pins')
 for i in range(5):
  group=rows[i*6:i*6+6]
  check(len({r['sha256'] for r in group})==1,'per-round digest')
  check([(r['case'],r['observed']) for r in group]==list(cases.items()),'result sequence')
  check(all(r['round']==i+1 and r['ok'] is True and r['ms']>0 for r in group),'measurement')
 logs=data['logs']
 check(len(logs)==len(set(logs))==25,'network count')
 for i,line in enumerate(logs):
  check(('DENIED /bin/wget' in line and ':38474 ' in line) if i%5==0 else ('ALLOWED /bin/wget' in line and ':38473 ' in line),'port and decision')
 h=read('verified')['sidecar']
 for name,word,action in [('verified','REQUEST','PREPARED REQUEST'),('checksum','REPAIR','REBUILT CHECKSUM'),('conflict','REPAIR','HOLD')]:
  d=read(name)
  check(d['response'].split()[0]==word and d['action']==action,name)
 check(read('verified-request')['state']=='UNAPPROVED' and read('verified-request')['sha256']==h,'request only')
 check(read('checksum')['sidecar']!=h and (base/'checksum.sha256').read_text().strip()==h,'repair')
 check(read('clean')['action']=='HOLD','initial false hold')
 for log,times in [('live.log','live.time'),('transcript','timing')]:
  raw=(base/log).read_bytes().split(b'\n',1)[1]
  size=sum(int(line.split()[1]) for line in (base/times).read_text().splitlines())
  check(b'COMMAND_EXIT_CODE="0"' in raw[size:] and (h.encode() if log=='live.log' else b'30 checks; 25 native decisions') in raw[:size],'terminal capture')
 print('PASS 30 checks, 25 network decisions, 5 pin mismatches, 3 routing cases, 2 recordings. Median check',statistics.median(r['ms'] for r in rows),'ms')
if __name__=='__main__':verify(Path(__file__).resolve().parent/'evidence')
