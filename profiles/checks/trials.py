"""Five isolated test packages. Never opens or resets the real release ledger."""
from pipeline import *
import deliver as d
import contextlib,uuid
expected={'destination':'POLICY DENIED','missing':'HTTP 403','modified':'HTTP 422','approved':'STAGED','duplicate':'HTTP 409','mismatch':'HELD'}
def run():
 origin=P.cwd()
 pins={r['sandbox'][3:]:r['policy'] for r in read('release.json')['profiles'][1:]}
 for name in pins: require(policy(name)==pins[name],'unexpected live policy')
 print('OpenShell / bc-delivery / effective',pins['delivery'][:16],flush=True)
 output=[]
 for i in range(1,6):
  path=origin/('round-'+str(i))
  path.mkdir()
  os.chdir(path)
  d.enabled=False
  d.archive=sandbox('build','cat',('BitCadence private test fixture '+str(i)+' '+str(uuid.uuid4())).encode())
  d.digest=sha(d.archive)
  require(sandbox('review','sha256sum',d.archive).decode().split()[0]==d.digest,'review')
  save('fixture.json',dict(id=i,sha256=d.digest,scope='private test only'))
  for name,want in expected.items():
   start=time.monotonic()
   stamp=now()
   if name=='mismatch':
    # Present the genuinely different Builder pin to the delivery preflight.
    actual=policy('delivery')
    got='HELD' if actual!=pins['build'] else 'UNEXPECTED MATCH'
   else:
    d.enabled=name not in ('missing','destination') and read('fixture.json')['sha256']==sha(d.archive)
    payload=d.archive if name!='modified' else bytes([d.archive[0]^1])+d.archive[1:]
    got=d.post('delivery',38474 if name=='destination' else 38473,payload)
   exists=P('staged.tar').exists()
   ok=(got==want and exists==(name in ('approved','duplicate','mismatch')) and (not exists or sha(P('staged.tar').read_bytes())==d.digest))
   row=dict(round=i,at=stamp,case=name,observed=got,ms=round((time.monotonic()-start)*1000),ok=ok,sha256=d.digest)
   output.append(row)
   with (origin/'record.jsonl').open('a') as f:print(json.dumps(row),file=f)
   print(i,name,got,row['ms'],'ms',flush=True)
   require(ok,name)
   if name=='destination' or name=='approved':
    time.sleep(.6)
    log=sp.check_output(['openshell','logs','bc-delivery','-n','90'],stderr=sp.STDOUT).decode()
    match=[s.replace(d.host,'[bridge]') for s in log.splitlines() if 'NET:OPEN' in s and (':38474 ' if name=='destination' else ':38473 ') in s]
    require(bool(match),'native log')
    print(match[-1],flush=True)
  os.chdir(origin)
 time.sleep(2)
 raw=sp.check_output(['openshell','logs','bc-delivery','-n','900'],stderr=sp.STDOUT).decode()
 logs=[s.replace(d.host,'[bridge]') for s in raw.splitlines() if 'NET:OPEN' in s and (':38474 ' in s or ':38473 ' in s) and float(s.split(']')[0][1:])>=epoch]
 save('trials.json',dict(start=epoch,finish=now(),pins=pins,expected=expected,tests=output,logs=logs))
 print(len(output),'checks;',len(logs),'native decisions',flush=True)
if __name__=='__main__':
 epoch=time.time()
 with d.HTTPServer((d.host,38473),d.Receiver) as a,d.HTTPServer((d.host,38474),d.Receiver) as b:
  for s in (a,b):d.threading.Thread(target=s.serve_forever,daemon=True).start()
  run()
