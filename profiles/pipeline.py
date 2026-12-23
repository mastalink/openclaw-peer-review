"""Run in a fresh trusted directory on the Jetson. No publication credentials."""
from pathlib import Path as P
import hashlib, subprocess as sp, json, io, tarfile, os, time, re, sys
from board import call
from datetime import datetime, timezone
def require(ok,reason):
    if not ok: raise SystemExit('HOLD '+reason)
def sha(b): return hashlib.sha256(b).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def read(f): return json.loads(P(f).read_bytes())
def save(f,x):
    with open(f,'x') as out: json.dump(x,out,indent=2)
def emit(role,status,detail):
    data=read('release.json')
    for row in data['profiles']:
        if row['role']==role:row.update(status=status,detail=detail)
    data['events'].append(now()[11:19]+' UTC   '+role+'   '+detail)
    data['events']=data['events'][-8:]
    P('next.json').write_text(json.dumps(data,indent=2))
    P('next.json').replace('release.json')
def sandbox(role,cmd,data=b'',*args):
    return sp.run(['openshell','sandbox','exec','bc-'+role,'--','sh','-ec',cmd,'sh',*args],input=data,capture_output=True,timeout=80,check=True).stdout
def policy(role):
    p=json.loads(sp.check_output(['openshell','policy','get','bc-'+role,'--full','-o','json']))
    require(p['status']=='effective' and p['policy']['landlock']['compatibility']=='hard_requirement',role)
    fs=p['policy']['filesystem_policy']
    require(set(fs['read_write'])==({'/dev/null'} if role=='review' else {'/tmp','/dev/null'}) and not fs.get('include_workdir'),role)
    net=p['policy'].get('network_policies',{})
    if role=='delivery':
        require(list(net)==['stage'] and net['stage']['endpoints']==[dict(host=os.environ['STAGING_IP'],port=38473)] and net['stage']['binaries']==[{'path':'/bin/wget'}],'scope')
    else:require(not net,'egress')
    return p['hash']
def boardjob(i):
    code,rows=call('GET','/api/jobs?limit=100')
    require(code==200,'board')
    return next(j for j in rows if j['id']==i)
def prepare():
    raw=read('foreman.raw')
    note=raw['payloads'][0]['text'].strip()
    require(20<len(note)<700 and all(w in note.lower() for w in ['builder','reviewer','delivery']),'foreman')
    require(note.lower().index('builder')<note.lower().index('reviewer')<note.lower().index('delivery'),'order')
    review=boardjob(os.environ['REVIEW_ID'])
    require(review['status']=='completed','peer review')
    source=P('inputs')
    names=['article.md','demo.mp4','captions.vtt']+['evidence/'+n for n in ['run.json','accepted.log','draft.txt','review.json','foreman.json','binding.json','audit.json','pairs.json','effective.json']]
    files={n:(source/n).read_bytes() for n in names}
    files['RELEASE.txt']=(note+'\n').encode()
    manifest={k:sha(v) for k,v in files.items()}
    files['SHA256SUMS']=''.join(h+'  '+k+'\n' for k,h in manifest.items()).encode()
    profiles=[dict(role='Foreman',sandbox='Jetson host',policy='OpenClaw',status='Complete',detail='Ordered three workers')]
    for role,key in [('Builder','build'),('Reviewer','review'),('Delivery','delivery')]:
        profiles.append(dict(role=role,sandbox='bc-'+key,policy=policy(key),status='Ready',detail='Policy verified'))
    save('release.json',dict(id='Preparing',sha256='',artifact='workshop.tar',profiles=profiles,events=[]))
    save('plan.json',dict(note=note,model=raw['meta']['agentMeta']['model'],peer=review['output_payload']['result'],review=review['id'],manifest=manifest))
    emit('Foreman','Complete','Build, review, then stage privately')
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w',format=tarfile.USTAR_FORMAT) as tar:
        for k,b in files.items():
            info=tarfile.TarInfo(k);info.size=len(b);tar.addfile(info,io.BytesIO(b))
    data=sandbox('build','''d=$(mktemp -d); cd "$d"
tar xf -
sha256sum -c SHA256SUMS >&2
if touch /sandbox/outside 2>/dev/null; then exit 90; fi
tar cf - article.md demo.mp4 captions.vtt RELEASE.txt SHA256SUMS evidence''',buf.getvalue())
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        require({m.name:tar.extractfile(m).read() for m in tar if m.isfile()}==files,'content')
    P('workshop.tar').write_bytes(data)
    emit('Builder','Complete','14 files packed • outside write denied')
    h=sha(data)
    require(sandbox('review','sha256sum',data).decode().split()[0]==h,'archive')
    require(sandbox('review','if touch /tmp/edit 2>/dev/null; then exit 91; fi; tar tf -',data).decode().count('demo.mp4')==1,'review')
    emit('Reviewer','Verified','SHA-256 matched • write denied')
    msg='Operator approval for a single private staging delivery of workshop.tar only. Never publish. Acknowledge the hash without tools. SHA256 '+h
    with open('ticket.lock','x'):pass
    code,r=call('POST','/api/jobs',dict(title='OpenShell / stage workshop.tar '+h[:12],description=msg,input_payload=msg,target_agent_role='antigravity',requires_approval=True,depends_on=[review['id']]))
    j=r.get('job',r)
    require(code in (200,201) and j['status']=='needs_approval','ticket')
    save('ticket.json',dict(id=j['id'],sha256=h,request=msg))
    d=read('release.json');d.update(id=j['id'],sha256=h);P('release.json').write_text(json.dumps(d,indent=2))
    emit('Delivery','Held','Awaiting approval for '+h[:12])
    print(j['id'],h,len(data))
if __name__=='__main__':prepare()
