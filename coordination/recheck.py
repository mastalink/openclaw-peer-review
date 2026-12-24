from coordinate import *
import sys
def finish(ids):
 candidate=P('candidate.py').read_text()
 require(sha(candidate.encode())==V2,'wrong candidate')
 reviews=peers(ids,candidate)
 data=read('screen.json')
 require(data['sha256']==V2,'wrong screen')
 for r in reviews:
  verdict=r['review'].split()[0].rstrip(':.').upper()
  require(verdict in ('PASS','HOLD'),'unstructured verdict')
  data['events'].append(r['at'][11:19]+' UTC '+r['worker']+' / '+r['id'][:8]+' / '+verdict)
 save('final.json',reviews)
 if all(r['review'].upper().startswith('PASS') for r in reviews):
  record(data,3,'Held','Peer checks passed • no delivery')
 else:record(data,3,'Held','Further changes requested')
if __name__=='__main__': finish(sys.argv[1:])
