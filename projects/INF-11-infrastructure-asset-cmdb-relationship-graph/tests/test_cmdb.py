import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from cmdb_graph import validate

BASE={"items":[{"id":"s","name":"Service","type":"service","owner":"Ops"},{"id":"a","name":"API","type":"application","owner":"Apps"}],"dependencies":[{"from":"s","to":"a"}]}

class CmdbTests(unittest.TestCase):
    def test_valid_graph(self): self.assertTrue(validate(BASE)["valid"])
    def test_duplicate_ids(self):
        d={**BASE,"items":BASE["items"]*2}; self.assertFalse(validate(d)["valid"])
    def test_dangling_reference(self):
        d={**BASE,"dependencies":[{"from":"s","to":"x"}]}; self.assertFalse(validate(d)["valid"])
    def test_cycle_detection(self):
        d={**BASE,"dependencies":[{"from":"s","to":"a"},{"from":"a","to":"s"}]}; self.assertIn("dependency cycle detected",validate(d)["errors"])
    def test_self_dependency(self):
        d={**BASE,"dependencies":[{"from":"s","to":"s"}]}; self.assertFalse(validate(d)["valid"])
    def test_service_without_dependency(self):
        d={**BASE,"dependencies":[]}; self.assertEqual(validate(d)["service_ids_without_dependencies"],["s"])

if __name__=="__main__": unittest.main()
