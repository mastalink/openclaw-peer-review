"""Run with python test_evidence.py. Changes are made only to temporary copies."""
import hashlib,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from evidence_lock import DIRS,verify_bundle
root=Path(__file__).resolve().parent

class PinnedEvidence(unittest.TestCase):
    def setUp(self):
        w=tempfile.TemporaryDirectory()
        self.addCleanup(w.cleanup)
        self.d=Path(w.name)
        for folder in DIRS:
            shutil.copytree(root/folder,self.d/folder)
        self.lock=self.d/'evidence-lock.json'
        shutil.copyfile(root/self.lock.name,self.lock)
        self.audit=self.d/'profiles/evidence/audit.json'

    def rejected(self,entry=None):
        with self.assertRaises(SystemExit):
            verify_bundle(self.d)
        if entry:
            for script in ['evidence_lock.py',entry]:
                shutil.copyfile(root/script,self.d/script)
            proc=subprocess.run([sys.executable,str(self.d/entry)],capture_output=True)
            self.assertNotEqual(proc.returncode,0)
            self.assertIn(b'FAIL ',proc.stderr)

    def test_original(self):
        self.assertEqual(verify_bundle(self.d),28)

    def test_missing(self):
        self.audit.unlink()
        self.rejected()

    def test_extra(self):
        (self.audit.parent/'unexpected').write_bytes(b'')
        self.rejected()

    def test_replaced_audit_hashes(self):
        rows=json.loads(self.audit.read_bytes())
        for row in rows: row['hash']='0'*64
        self.audit.write_bytes(json.dumps(rows).encode())
        self.rejected('profiles/verify.py')

    def test_consistent_digest_substitution(self):
        f=self.d/'profiles/checks/evidence/trials.json'
        data=json.loads(f.read_bytes())
        for row in data['tests']: row['sha256']='0'*63+str(row['round'])
        f.write_bytes(json.dumps(data).encode())
        self.rejected('profiles/checks/validate.py')

    def test_rewritten_lock(self):
        self.audit.write_bytes(b'[]')
        manifest=json.loads(self.lock.read_bytes())
        manifest['profiles/evidence/audit.json']=hashlib.sha256(b'[]').hexdigest()
        self.lock.write_bytes(json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n')
        self.rejected()

    def test_remove_record_and_entry(self):
        self.audit.unlink()
        manifest=json.loads(self.lock.read_bytes())
        del manifest['profiles/evidence/audit.json']
        self.lock.write_bytes(json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n')
        self.rejected()

    def test_empty_lock(self):
        self.lock.write_bytes(b'{}')
        self.rejected()

    def test_altered_checklist(self):
        (self.d/'evidence/accepted.log').write_bytes(b'changed')
        self.rejected('verify_run.py')

    def test_cli_isolated(self):
        (self.d/'hashlib.py').write_text("raise RuntimeError('unexpected import')")
        def run():
            return subprocess.run([sys.executable,'-I',str(root/'evidence_lock.py'),str(self.d)],cwd=self.d,capture_output=True)
        result=run()
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(b'28 records',result.stdout)
        self.audit.write_bytes(b'[]')
        self.assertIn(b'FAIL profiles/evidence/audit.json',run().stderr)

    def test_cli_requires_isolation(self):
        result=subprocess.run([sys.executable,str(root/'evidence_lock.py'),str(self.d)],capture_output=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn(b'-I',result.stderr)

if __name__=='__main__': unittest.main()
