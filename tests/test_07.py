import unittest
import organizer as o
from test_04 import source
from test_05 import p
class TestPlan(unittest.TestCase):
 def test_partial_unassigned(self):
  s=source();x=o.plan([s],[p()],{},{});self.assertEqual(x["coverage"],{"conversations":1,"messages":2,"assigned_messages":1,"unassigned_messages":1,"multi_project_messages":0,"archive_only_conversations":0,"empty_conversations":0})
 def test_no_projects(self):
  x=o.plan([source()],[],{},{});self.assertEqual(x["coverage"]["archive_only_conversations"],1);self.assertEqual(x["projects"],[])
 def test_multiple_coverage_not_double_counted(self):
  x=o.plan([source()],[p(),p("q")],{},{});self.assertEqual(x["coverage"]["assigned_messages"],1);self.assertEqual(x["coverage"]["multi_project_messages"],1)
 def test_digest_one_per_issue(self):
  x=o.plan([source()],[p(),p("q")],{},{});files=o.render(x,[source()]);self.assertEqual(sum(k.endswith("digest.txt") for k in files),2)
 def test_raw_once(self):
  x=o.plan([source()],[p(),p("q")],{},{});files=o.render(x,[source()]);self.assertEqual(sum(k.startswith("archive/") for k in files),1)
 def test_no_unrelated_digest(self):
  files=o.render(o.plan([source()],[],{},{}),[source()]);self.assertFalse(any(k.endswith("digest.txt") for k in files))
 def test_deterministic(self):
  a=source();b={**a,"id":"d"}
  self.assertEqual(o.render(o.plan([a,b],[p()],{},{}),[a,b]),o.render(o.plan([b,a],[p()],{},{}),[b,a]))
 def test_digest_five_sections(self):
  x=o.plan([source()],[p()],{},{});f=o.render(x,[source()]);t=next(v.decode() for k,v in f.items() if k.endswith("digest.txt"))
  for kind in o.NOTE_TYPES:self.assertIn("["+kind+"]",t)
