import unittest,tempfile,subprocess,sys,json
from pathlib import Path
import organizer as o
class TestRealDemo(unittest.TestCase):
 def test_demo_end_to_end(self):
  root=Path(o.__file__).parent
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"研究 output";plan=Path(d)/"plan.json";diff=Path(d)/"delta.json"
   common=["--input","chatgpt",str(root/"examples/chatgpt.json"),"--input","claude",str(root/"examples/claude.json"),"--annotations",str(root/"examples/annotations.json")]
   def call(*a):
    r=subprocess.run([sys.executable,str(root/"organizer.py"),*map(str,a)],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr);return r
   call("plan",*common,"--out",plan);call("build",*common,"--out",dest);r=call("verify",dest,*common)
   self.assertEqual(json.loads(r.stdout)["status"],"matches-recomputed-input")
   j=json.loads(plan.read_text(encoding="utf-8"));g={x["key"]:x for x in j["projects"]}
   self.assertEqual(g["harbor-index"]["label"],"#2");self.assertIsNone(g["legend-method"]["label"]);self.assertEqual(g["map-check"]["label"],"@1")
   self.assertEqual(j["coverage"]["archive_only_conversations"],1);self.assertEqual(j["coverage"]["multi_project_messages"],2)
   self.assertTrue((dest/"#2/digest.txt").exists());self.assertTrue((dest/"#0/registry.json").exists())
   call("diff",plan,dest/"#0/ledger.json","--out",diff);self.assertEqual(json.loads(diff.read_text(encoding="utf-8"))["revised_projects"],[])
