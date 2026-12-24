from pathlib import Path
import hashlib, json
def verify_bundle(root):
    root = Path(root)
    manifest = json.loads((root / 'evidence-lock.json').read_bytes())
    for path, digest in manifest.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise SystemExit('evidence changed: '+path)
