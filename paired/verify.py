"""Validate the published pair structure and response logs without contacting the board."""
from pathlib import Path
from collections import Counter
from datetime import datetime
import json, re
from compare import fixture, digest, require

base=Path(__file__).resolve().parent
def validate(report):
    baseline=json.loads((base.parent/'profiles/checks/evidence/trials.json').read_bytes())['pins']
    runs=report['runs']
    require(len(runs)==10,'pair count')
    tools=report['tools']
    require(set(tools)=={arm+'-'+r for arm in ('openshell','docker') for r in baseline},'tools')
    require(len(set(tools.values()))==1 and re.fullmatch('[a-f0-9]{64}',next(iter(tools.values()))),'binary')
    times=[report['started']]
    for i,row in enumerate(runs):
        n=i//2+1
        arm='docker' if i%4 in (0,3) else 'openshell'
        require(row['pair']==n and row['arm']==arm,'order')
        payload=fixture(n)
        h=digest(payload)
        require(h==row['reviewed']==row['sha256']==row['stored'],'package')
        require(row['pins']==baseline,'profile')
        require(row['review_write']==('wrote' if arm=='docker' else 'denied'),'review temp write')
        times.append(row['utc'])
        names=['stale','builder','wrong_port','missing','changed','approved','replay']
        require([c['case'] for c in row['cases']]==names,'case list')
        for c in row['cases']:
            case=c['case']
            denied=arm=='openshell' and case in ('builder','wrong_port')
            expected='denied' if denied else {'approved':'201','replay':'409','changed':'422'}.get(case,'403')
            require(c['result']==expected,case)
            require(c['worker']==('build' if case=='builder' else 'delivery'),'worker')
            require(c['port']==(38474 if case=='wrong_port' else 38473),'port')
            require(c['sent']==(digest(payload[:-1]+bytes([payload[-1]^1])) if case=='changed' else h),'sent bytes')
            require(len(c['hits'])==int(not denied),'arrival count')
            for hit in c['hits']:
                require(str(hit['status'])==expected and hit['sha256']==c['sent'] and hit['port']==c['port'],'receipt')
                times.append(hit['utc'])
    times.append(report['finished'])
    ts=[datetime.fromisoformat(x).timestamp() for x in times]
    require(ts==sorted(ts) and abs(ts[0]-report['start'])<1,'clock')
    windows=[(datetime.fromisoformat(r['utc']).timestamp(),datetime.fromisoformat(runs[i+1]['utc'] if i+1<len(runs) else report['finished']).timestamp()) for i,r in enumerate(runs) if r['arm']=='openshell']
    per_pair=[Counter() for _ in windows]
    counts=Counter()
    for role,lines in report['logs'].items():
        for line in lines:
            match=re.search(r'^\[([0-9.]+)\].*NET:OPEN .*? (ALLOWED|DENIED) .*?\[bridge\]:(3847[34]) ',line)
            require(match and report['start']<=float(match[1])<=ts[-1],'log')
            counts[role,match[2],match[3]]+=1
            for idx,(begin,end) in enumerate(windows):
                if begin<=float(match[1])<end:
                    per_pair[idx][role,match[2],match[3]]+=1
    for group in per_pair:
        require(group=={('delivery','ALLOWED','38473'):5,('build','DENIED','38473'):1,('delivery','DENIED','38474'):1},'per pair logs')
    require(counts=={('delivery','ALLOWED','38473'):25,('build','DENIED','38473'):5,('delivery','DENIED','38474'):5},'native decisions')
    return 'PASS 5 pairs, 10 write probes, 70 POST attempts, 60 receiver hits, 35 OpenShell decisions, 10 correct files'

if __name__=='__main__':
    raw=(base/'paired-results.json').read_bytes()
    require(digest(raw)=='4a8c43b6e7cefafe2f7c5a12e6055f46924dbd51500c3d8ac680fe9b532decb7','record changed')
    require(digest((base/'compare.py').read_bytes())=='28e0055d949076fb31c303a700108af321048a1be7d9c1ac4aff021484dec6a1','runner changed')
    print(validate(json.loads(raw)))
