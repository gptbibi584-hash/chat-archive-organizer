import unittest
import organizer as o
from test_04 import source,ref
from test_05 import p
def group():return o.groups(o.sources([source()]),[p()])[0]
def review(g,score=80):return {"score":score,"reviewer":"local-reviewer","project_sha256":o.digest(g),"empirical":True,"files_sufficient":True,"material_ids":["doc-1"],"evidence_refs":[ref()]}
class TestGate(unittest.TestCase):
 def test_80(self):
  g=group();r=o.assign([g],{},{"p":review(g)},o.sources([source()]))
  self.assertEqual(r["projects"][0]["label"],"#1")
 def test_79(self):
  g=group();r=o.assign([g],{},{"p":review(g,79)},o.sources([source()]))
  self.assertIsNone(r["projects"][0]["label"])
 def test_stale(self):
  g=group();rv=review(g);g["title"]="new"
  self.assertEqual(o.assign([g],{},{"p":rv},o.sources([source()]))["projects"][0]["gate"],"stale-review")
 def test_no_files(self):
  g=group();rv=review(g);rv["files_sufficient"]=False
  self.assertIsNone(o.assign([g],{},{"p":rv},o.sources([source()]))["projects"][0]["label"])
 def test_gap_fill(self):
  g=group();r=o.assign([g],{"gone":"#1","old":"#3"},{"p":review(g)},o.sources([source()]))
  self.assertEqual(r["registry"],{"gone":"#1","old":"#3","p":"#2"})
 def test_existing_stable_even_without_review(self):
  g=group();r=o.assign([g],{"p":"#7"},{},o.sources([source()]))
  self.assertEqual(r["projects"][0]["label"],"#7");self.assertEqual(r["projects"][0]["gate"],"review-needed")
 def test_duplicate_labels(self):
  with self.assertRaises(o.Invalid):o.assign([],{"p":"#1","q":"#1"},{},{})
 def test_task_namespace(self):
  g=o.groups(o.sources([source()]),[p(kind="task")])[0];self.assertEqual(o.assign([g],{}, {},o.sources([source()]))["projects"][0]["label"],"@1")
 def test_review_outside(self):
  g=group();rv=review(g);rv["evidence_refs"][0]["message_id"]="m2"
  with self.assertRaises(o.Invalid):o.assign([g],{},{"p":rv},o.sources([source()]))
