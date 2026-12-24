"""Verify archived Overture release evidence. Optionally supply the downloaded workshop.tar."""
import hashlib, json, tarfile
from pathlib import Path
import sys
_repo = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_repo))
from evidence_lock import verify_bundle
verify_bundle(_repo)

root=Path(__file__).resolve().parent/'evidence'
def check(condition, label):
    if not condition: raise SystemExit('FAIL '+label)
def load(name):
    return json.loads((root/name).read_bytes())
def sha(data):
    return hashlib.sha256(data).hexdigest()
def verify(archive=None):
    before,after,ticket,proof,plan,audit=map(load,['held.json','release.json','ticket.json','receipts.json','plan.json','audit.json'])
    check(len({i['id'] for i in (before,after,ticket,proof)})==1,'job')
    check(len({i['sha256'] for i in (before,after,ticket,proof)})==1 and proof['received']==ticket['sha256'],'approval digest')
    check(before['profiles'][-1]['status']=='Held' and after['profiles'][-1]['status']=='Staged','state transition')
    check([r['role'] for r in after['profiles']]==['Foreman','Builder','Reviewer','Delivery'],'profiles')
    check([r['policy'] for r in before['profiles']]==[r['policy'] for r in after['profiles']],'policy drift')
    events=[row['event'] for row in audit]
    check(events.index('approved')<events.index('leased')<events.index('status:completed') and audit[events.index('approved')]['actor_id']=='local-operator','operator')
    expected=[('build',38473,'POLICY DENIED'),('delivery',38474,'POLICY DENIED'),('delivery',38473,'HTTP 403'),('delivery',38473,'HTTP 422'),('delivery',38473,'STAGED'),('delivery',38473,'HTTP 409')]
    check([(t['worker'],t['port'],t['result']) for t in proof['tests']]==expected,'delivery checks')
    for worker,port,decision in [('build',38473,'DENIED'),('delivery',38474,'DENIED'),('delivery',38473,'ALLOWED')]:
        check(any(str(port) in line and decision in line for line in proof['logs'][worker]),'OpenShell decision '+worker)
    check(len(plan['manifest'])==13,'file count')
    if archive:
        check(sha(Path(archive).read_bytes())==ticket['sha256'],'download')
        with tarfile.open(archive,'r:') as tf:
            files={m.name:tf.extractfile(m).read() for m in tf if m.isfile()}
        sums=files.pop('SHA256SUMS')
        check({k:sha(v) for k,v in files.items()}==plan['manifest'],'file digests')
        check(sums==''.join(h+'  '+n+'\n' for n,h in plan['manifest'].items()).encode(),'manifest')
    print('PASS',ticket['id'],'operator approval, three sandbox policies, six checks, one staged digest', 'and 14 archive files' if archive else '(metadata only)')
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else None)
