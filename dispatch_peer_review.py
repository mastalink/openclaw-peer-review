import json, urllib.request, urllib.error, os, time, subprocess, sys
T=open(os.path.expanduser('~/demo/.board-token')).read().strip(); B=os.environ['BITCADENCE_URL'].rstrip('/')
def call(method,path,payload=None):
    req=urllib.request.Request(B+path,data=json.dumps(payload).encode() if payload is not None else None,headers={'Authorization':'Bearer '+T,'Content-Type':'application/json'},method=method)
    try:
        with urllib.request.urlopen(req,timeout=20) as r: return r.status,json.load(r)
    except urllib.error.HTTPError as e:
        try: return e.code,json.load(e)
        except: return e.code,{}
def p(s=''): print(s,flush=True)
p('=== Peer review, then execute. OpenClaw on Jetson, governed by BitCadence ===')
p(subprocess.check_output(['uname','-a']).decode().strip())
s,r=call('GET','/healthz'); p(f'BitCadence board health: {r}')
task="FILMED RUN (OpenClaw demo, Dec 23): Review this DEV outline in <=5 bullets; do not publish. Outline: OpenClaw on Jetson dispatches peer review via BitCadence, human approves execute, OpenShell denies publish. Flag one risk + one improvement."
ids={}
for role in ('antigravity','codex'):
    s,r=call('POST','/api/jobs',{'title':'Peer review: DEV outline gate (do not publish)','target_agent_role':role,'description':task,'input_payload':task})
    j=r.get('job',r); ids[role]=j['id']; p(f"Dispatched review -> {role}: job {j['id'][:8]} status {j['status']}")
s,r=call('POST','/api/jobs',{'title':'Execute: build local bundle manifest only (inert)','target_agent_role':'muse','description':'Inert execute: local bundle + hash manifest only. No publish/spend/delete/push.','input_payload':'inert bundle manifest only','requires_approval':True,'depends_on':list(ids.values())})
e=r.get('job',r); eid=e['id']; p(f"Execute job {eid[:8]} status {e['status']} (waiting on reviews, approval required)")
json.dump({'reviews':ids,'execute':eid},open(os.path.expanduser('~/demo/film-ids.json'),'w'))
t0=time.time()
while time.time()-t0<1800:
    s,r=call('GET','/api/jobs?limit=50'); jobs={j['id']:j for j in r}
    st={role:jobs[i]['status'] for role,i in ids.items()}; es=jobs[eid]['status']
    p(f"[{int(time.time()-t0)}s] reviews {st} execute {es}")
    if es=='needs_approval': break
    time.sleep(20)
else: raise SystemExit('Reviews timed out. Held.')
if set(st.values())!={'completed'}: raise SystemExit('Incomplete review')
p('=== Governance layer: Jetson tries to approve its own execute job ===')
s,r=call('POST',f'/api/jobs/{eid}/approve',{}); p(f'self-approve -> HTTP {s}: {r.get("detail",r)}')
if s!=403: raise SystemExit('Unexpected approval response')
p('=== Waiting for human approval (Joseph) ===')
while time.time()-t0<3600:
    s,r=call('GET','/api/jobs?limit=50'); jobs={j['id']:j for j in r}; es=jobs[eid]['status']
    p(f"[{int(time.time()-t0)}s] execute {es}")
    if es in ('pending','leased','completed'): break
    time.sleep(15)
else: raise SystemExit('Approval wait timed out. Held.')
p('Board released job. Verify approver in audit log.')
