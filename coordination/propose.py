from coordinate import *
def propose():
 data=read('screen.json')
 require(read('routing.json')['answer']=='HOLD' and data['profiles'][0]['status']=='Held','expected automatic hold')
 require(peers(IDS,P('proposal.py').read_text())==read('peers.json'),'peer drift')
 record(data,1,'Running','Codex requested isolated v2 build')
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
if __name__=='__main__': propose()
