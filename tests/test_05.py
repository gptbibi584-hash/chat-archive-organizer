import unittest
import organizer as o
from test_04 import source,ref
def p(k="p",kind="research"):return {"key":k,"title":"Study","kind":kind,"members":[{"provider":"manual","conversation_id":"c","message_id":"m"}],"notes":[{"kind":"decision","text":"選擇A","refs":[ref()]}]}
class TestGrouping(unittest.TestCase):
 def test_scope(self):
  g=o.groups(o.sources([source()]),[p()]);self.assertEqual(g[0]["notes"][0]["kind"],"decision")
 def test_no_unassigned_reference(self):
  x=p();x["members"][0]["message_id"]="m2"
  with self.assertRaises(o.Invalid):o.groups(o.sources([source()]),[x])
 def test_multi_project_same_message(self):
  self.assertEqual(len(o.groups(o.sources([source()]),[p(),p("q")])),2)
 def test_repeated_group(self):
  with self.assertRaises(o.Invalid):o.groups(o.sources([source()]),[p(),p()])
 def test_fact_is_claim(self):
  x=p();x["notes"][0]["kind"]="fact"
  self.assertEqual(o.groups(o.sources([source()]),[x])[0]["notes"][0]["kind"],"fact")
 def test_assistant_decision_rejected(self):
  x=p();x["members"][0]["message_id"]="m2";x["notes"][0]["refs"]=[{"provider":"manual","conversation_id":"c","message_id":"m2","sha256":o.digest("proposal"),"start":0,"end":8,"quote":"proposal"}]
  with self.assertRaises(o.Invalid):o.groups(o.sources([source()]),[x])
 def test_dedup_notes(self):
  x=p();x["notes"]*=2
  self.assertEqual(len(o.groups(o.sources([source()]),[x])[0]["notes"]),1)
 def test_task_type(self):
  self.assertEqual(o.groups(o.sources([source()]),[p(kind="task")])[0]["kind"],"task")
