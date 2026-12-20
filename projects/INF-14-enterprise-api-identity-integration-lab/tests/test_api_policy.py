import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from api_policy import validate
BASE={"operations":[{"id":"r","method":"GET","path":"/r","auth":"oauth2","required_scopes":["r:read"]}],"requests":[{"caller":"a","operation_id":"r","granted_scopes":["r:read"]}]}
class ApiPolicyTests(unittest.TestCase):
 def test_valid_catalogue(self): self.assertTrue(validate(BASE)["valid"])
 def test_scope_granted(self): self.assertTrue(validate(BASE)["decisions"][0]["allowed"])
 def test_scope_missing(self):
  d={**BASE,"requests":[{"caller":"a","operation_id":"r","granted_scopes":[]}]}; self.assertFalse(validate(d)["decisions"][0]["allowed"])
 def test_unknown_operation(self):
  d={**BASE,"requests":[{"caller":"x","operation_id":"z","granted_scopes":[]}]}; self.assertFalse(validate(d)["decisions"][0]["allowed"])
 def test_duplicate_ids(self):
  d={**BASE,"operations":BASE["operations"]*2}; self.assertFalse(validate(d)["valid"])
 def test_unsupported_method(self):
  d={**BASE,"operations":[{**BASE["operations"][0],"method":"TRACE"}]}; self.assertFalse(validate(d)["valid"])
if __name__=="__main__": unittest.main()
