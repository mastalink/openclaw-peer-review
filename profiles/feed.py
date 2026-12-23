from pathlib import Path
import json,re,datetime
def append_decisions(release,events):
 recent={}
 for line in events:
  match=re.search(r'^\[([0-9.]+)\].*?\b(ALLOWED|DENIED) /bin/wget\(\d+\) -> \[bridge\]:(3847[34]) ',line)
  if match:
   stamp=datetime.datetime.fromtimestamp(float(match[1]),datetime.timezone.utc).strftime('%H:%M:%S')
   recent[match[2]]=stamp+' UTC OpenShell probe • '+match[2]+' wget / TCP '+match[3]
 for case in ['verified','checksum','conflict']:
  p=Path('checks')/(case+'.json')
  if p.exists():
   data=json.loads(p.read_text())
   if data.get('action') in ('PREPARED REQUEST','REBUILT CHECKSUM','HOLD') and re.fullmatch(r'\d\d:\d\d:\d\d',data['at'][11:19]):
    recent[case]=data['at'][11:19]+' UTC OpenClaw test • '+case+' / '+data['action']
 release['events']=(release['events']+sorted(recent.values()))[-8:]
