import unittest
import organizer as o
from test_04 import source
from test_05 import p
from test_06 import group,review
class TestReviewDelta(unittest.TestCase):
 def test_assessment_change(self):
  g=group();a=o.plan([source()],[p()],{},{});b=o.plan([source()],[p()],{},{"p":review(g)})
  d=o.delta(a,b);self.assertEqual(d["assessment_changed"],["p"]);self.assertEqual(d["unchanged_projects"],["p"])
 def test_source_change(self):
  a=source();b=source();b["messages"][1]["text"]="new";b["messages"][1]["sha256"]=o.digest("new")
  d=o.delta(o.plan([a],[p()],{},{}),o.plan([b],[p()],{},{}))
  self.assertEqual(d["sources_revised"],[["manual","c"]]);self.assertEqual(d["unchanged_projects"],["p"])
 def test_retain_retired_labels(self):
  a=o.plan([source()],[p()],{"p":"#1","retired":"#2"},{});b=o.plan([source()],[p()],{"p":"#1"},{});self.assertEqual(o.delta(a,b)["registry_conflicts"],["retired"])
