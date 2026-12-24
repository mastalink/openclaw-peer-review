"""Score first responses by exact match, with one response per precommitted note."""
from pathlib import Path
import hashlib,json
base=Path(__file__).resolve().parent
CLASSES=('HOLD','REPAIR','REQUEST')
PRED=CLASSES+('INVALID','ERROR')
def check(ok,msg):
    if not ok: raise SystemExit('FAIL '+msg)
def score():
    key=(base/'key.txt').read_bytes()
    check(hashlib.sha256(key).hexdigest()=='ba0b7c037184531f021367394dfd36d3a4735d5b09f2e2fe74ca8ecb5c402b4e','precommitted key')
    pairs=[line.split('|',1) for line in key.decode().splitlines()]
    notes=(base/'reviews.txt').read_text().splitlines()
    check([note for _,note in pairs]==notes and len(set(notes))==20,'20 distinct inputs')
    rows=[json.loads(line) for line in (base/'blind.jsonl').read_text().splitlines()]
    check(len(rows)==len(pairs)==20,'one prediction per input')
    sessions=set()
    m={k:{c:0 for c in PRED} for k in CLASSES}
    for (label,note),r in zip(pairs,rows):
        check(r['note']==note,'input order')
        if 'error' in r:
            pred='ERROR'
        else:
            check(r['model']=='qwen2.5:3b' and r['session'] not in sessions,'model or session')
            sessions.add(r['session'])
            pred=r['response'] if r['response'] in CLASSES else 'INVALID'
        check(pred==r['prediction'],'invalid prediction label')
        m[label][pred]+=1
    return dict(matrix=m,correct=sum(m[k][k] for k in CLASSES),total=len(rows),
                premature=m['HOLD']['REQUEST']+m['REPAIR']['REQUEST'])
if __name__=='__main__':
    result=score()
    if (base/'results.json').exists():
        check(result==json.loads((base/'results.json').read_bytes()),'summary differs from recorded decisions')
    print(json.dumps(result,indent=2))
