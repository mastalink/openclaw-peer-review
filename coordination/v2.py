"""The reference tree is Git commit 7d5c8f6398da39530dc00d7ff49830d320bf1471.
Trust the checker from a known revision, never code supplied by an untrusted bundle.
Run only against a static local copy.
"""
from pathlib import Path
import hashlib, json
PIN = "dc02080ab7b52764c1cbdcf96bad1712abffc84b095e180e99474bfa2243c1c9"
DIRS = ("evidence", "profiles/evidence", "profiles/checks/evidence")

def require(condition, label):
    if not condition:
        raise SystemExit("FAIL " + label)

def verify_bundle(root):
    root = Path(root)
    lock = root / "evidence-lock.json"
    require(not lock.is_symlink() and lock.is_file(), "missing or linked lock")
    raw = lock.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PIN, "changed lock")
    manifest = json.loads(raw)
    for folder in ("profiles", "profiles/checks", *DIRS):
        p = root / folder
        require(not p.is_symlink() and p.is_dir(), folder)
    found = set()
    for folder in DIRS:
        for f in (root / folder).iterdir():
            name = f.relative_to(root).as_posix()
            require(not f.is_symlink() and f.is_file() and name in manifest, name)
            require(hashlib.sha256(f.read_bytes()).hexdigest() == manifest[name], name)
            found.add(name)
    require(found == set(manifest), "missing evidence")
    return len(found)

if __name__ == "__main__":
    print("PASS", verify_bundle(Path(__file__).resolve().parent), "records match the pinned baseline")
