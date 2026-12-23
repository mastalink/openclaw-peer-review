import unittest,importlib.util,sys,tempfile,os,types
from pathlib import Path
from unittest.mock import patch
sys.modules['board']=types.SimpleNamespace(call=None)
import pipeline
class Scope(unittest.TestCase):
 def check(self,role,**changes):
  p=dict(status='effective',hash='p',policy=dict(landlock=dict(compatibility='hard_requirement'),filesystem_policy=dict(read_write=['/dev/null']+([] if role=='review' else ['/tmp']),include_workdir=False)))
  if role=='delivery':p['policy']['network_policies']={'stage':dict(binaries=[dict(path='/bin/wget')],endpoints=[dict(host='172.17.0.1',port=38473)])}
  p['policy'].update(changes)
  with patch.dict(os.environ,STAGING_IP='172.17.0.1'),patch.object(pipeline.sp,'check_output',return_value=pipeline.json.dumps(p)):
   return pipeline.policy(role)
 def test_expected_profiles(self):
  for role in ['review','build','delivery']:self.assertEqual('p',self.check(role))
 def test_reviewer_write(self):
  with self.assertRaises(SystemExit):self.check('review',filesystem_policy=dict(read_write=['/dev/null','/tmp']))
 def test_network_added(self):
  with self.assertRaises(SystemExit):self.check('build',network_policies={'any':{}})
 def test_wrong_port(self):
  with self.assertRaises(SystemExit):self.check('delivery',network_policies={'stage':dict(binaries=[dict(path='/bin/wget')],endpoints=[dict(host='172.17.0.1',port=38474)])})
 def test_unenforced_landlock(self):
  with self.assertRaises(SystemExit):self.check('delivery',landlock=dict(compatibility='best_effort'))
if __name__=='__main__':unittest.main()
