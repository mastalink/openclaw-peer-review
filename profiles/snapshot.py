"""Publish only the workshop status fields. Install next to release.json."""
from pathlib import Path
import json
import subprocess
import re
coord=Path("checks/coord/screen.json")
review=coord.is_file() and Path("checks/coord/display").is_file()
release=json.loads((coord if review else Path("release.json")).read_text())
profiles=release["profiles"]
for row in profiles[1:]:
    sandbox=row["sandbox"]
    if sandbox not in {"bc-review","bc-build","bc-delivery"}:raise ValueError("unknown sandbox")
    raw=subprocess.check_output(["openshell","policy","get",sandbox,"-o","json"],timeout=4)
    current=json.loads(raw)
    if current["status"]!="effective" or current["hash"]!=row["policy"]:
        row.update(status="Blocked",detail="Policy mismatch. Check effective policy.")
logs=subprocess.check_output(["openshell","logs","bc-delivery","-n","150"],stderr=subprocess.STDOUT,timeout=4).decode()
events=[re.sub(r'\b(?:\d{1,3}\.){3}\d{1,3}\b','[bridge]',line)[:220] for line in logs.splitlines() if 'NET:OPEN' in line and ('DENIED' in line or 'ALLOWED' in line)][-6:]
from feed import append_decisions
if not review:append_decisions(release,events)
print(json.dumps(dict(release=release,job=release['id'],sandbox='bc-delivery',foreman='OpenClaw / '+json.loads(Path('plan.json').read_text())['model'],policy=profiles[-1]['policy'][:12],status=profiles[-1]['status'],events=events)))
