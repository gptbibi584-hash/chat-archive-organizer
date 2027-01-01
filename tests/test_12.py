import unittest
import organizer as o
from test_04 import source
from test_05 import p
class TestDelta(unittest.TestCase):
 def test_same(self):
  x=o.plan([source()],[p()],{},{});self.assertEqual(o.delta(x,x)["unchanged_projects"],["p"])
 def test_revised(self):
  x=o.plan([source()],[p()],{},{});q=p();q["title"]="Changed";y=o.plan([source()],[q],{}, {})
  self.assertEqual(o.delta(x,y)["revised_projects"],["p"])
 def test_lost_project_label_warning(self):
  x=o.plan([source()],[p()],{"p":"#1"},{});y=o.plan([source()],[p()],{"p":"#2"},{})
  self.assertEqual(o.delta(x,y)["registry_conflicts"],["p"])
 def test_added_removed(self):
  x=o.plan([source()],[p()],{},{});y=o.plan([source()],[p("q")],{}, {})
  d=o.delta(x,y);self.assertEqual(d["added_projects"],["q"]);self.assertEqual(d["missing_projects"],["p"])
