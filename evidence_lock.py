"""The reference tree is Git commit 7d5c8f6398da39530dc00d7ff49830d320bf1471.
Trust the checker from a known revision, never code supplied by an untrusted bundle.
Run only against a static local copy.
"""
import sys
if __name__ == "__main__" and not sys.flags.isolated:
    raise SystemExit("Use python3 -I /trusted/evidence_lock.py /path/to/static-release")
from pathlib import Path
import hashlib, json, stat
PIN = "dc02080ab7b52764c1cbdcf96bad1712abffc84b095e180e99474bfa2243c1c9"
DIRS = ("evidence", "profiles/evidence", "profiles/checks/evidence")

def require(condition, label):
    if not condition:
        raise SystemExit("FAIL " + label)

def ordinary(path):
    info = path.lstat()
    return not stat.S_ISLNK(info.st_mode) and not (
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )

def verify_bundle(root):
    root = Path(root)
    require(root.is_dir() and ordinary(root), "invalid bundle root")
    lock = root / "evidence-lock.json"
    require(lock.is_file() and ordinary(lock), "missing or linked lock")
    raw = lock.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PIN, "changed lock")
    manifest = json.loads(raw)
    for folder in ("profiles", "profiles/checks", *DIRS):
        p = root / folder
        require(p.is_dir() and ordinary(p), folder)
    found = set()
    for folder in DIRS:
        for f in (root / folder).iterdir():
            name = f.relative_to(root).as_posix()
            require(f.is_file() and ordinary(f) and name in manifest, name)
            require(hashlib.sha256(f.read_bytes()).hexdigest() == manifest[name], name)
            found.add(name)
    require(found == set(manifest), "missing evidence")
    return len(found)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I /trusted/evidence_lock.py /path/to/static-release")
    print("PASS", verify_bundle(sys.argv[1]), "records match the pinned baseline")
