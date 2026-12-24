"""Offline consistency check for the archived BitCadence run. No network or credentials."""
import hashlib
import json
from pathlib import Path
import sys
_repo = Path(__file__).resolve().parents[0]
sys.path.insert(0, str(_repo))
from evidence_lock import verify_bundle
verify_bundle(_repo)


root = Path(__file__).resolve().parent / "evidence"
def check(ok, label):
    if not ok:
        raise SystemExit("FAIL " + label)

def read(name):
    return json.loads((root / name).read_bytes())

run = read("run.json")
names = {"draft.txt", "binding.json", "foreman.json", "review.json", "effective.json", "pairs.json", "audit.json", "accepted.log"}
check(set(run["files"]) == names, "manifest")
for name in sorted(names):
    check(hashlib.sha256((root / name).read_bytes()).hexdigest() == run["files"][name], name)
binding = read("binding.json")
digest = binding["sha256"]
check(binding == run["binding"] and digest == run["file_sha256"] == run["files"]["draft.txt"], "draft binding")
reviews = read("review.json")
check(len(reviews) == 2 and {j["id"] for j in reviews} == set(run["board"]["dependencies"]) and all(j["status"] == "completed" and j["result"].startswith("PASS") for j in reviews), "review prerequisites")
audit = read("audit.json")
events = [e["event"] for e in audit]
check(events.index("approved") < events.index("leased") < events.index("status:completed"), "approval order")
check(audit[events.index("approved")]["actor_id"] == "local-operator" and run["board"]["status"] == "completed", "operator")
check("CHANGED\nACCEPT\nREPLAY" in (root / "accepted.log").read_text(), "single use")
policy = read("effective.json")
check(policy["hash"] == run["policy"] and policy["sandbox"] == run["sandbox"] and policy["status"] == "effective", "policy")
p = read("pairs.json")
check(len(p["receipts"]) == len(set(p["receipts"])) == len(p["pairs"]) == len(p["denials"]) == 5, "pair count")
for i, (pair, denial) in enumerate(zip(p["pairs"], p["denials"]), 1):
    check(pair["pair"] == i and pair["host_receipts"] == 1 and pair["sandbox_receipts"] == 0, "delivery")
    check(pair["transcript"].count(digest + "  draft.txt") == 2 and "Permission denied" in pair["transcript"], "file checks")
    check("transparent_tcp_policy_denied" in denial and "DENIED /bin/wget" in denial, "supervisor")
print("PASS", binding["id"], "operator approval, single use, 5 host receipts, 5 denials, 10 matching file hashes")
