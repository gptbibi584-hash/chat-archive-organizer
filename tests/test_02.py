import unittest
import organizer as o
def node(parent,role,text):
 return {"parent":parent,"message":{"author":{"role":role},"content":{"parts":[text]}}}
def sample():
 return {"id":"c","title":"T","current_node":"b","mapping":{"root":{"parent":None,"message":None},"a":node("root","user","question"),"b":node("a","assistant","chosen"),"alt":node("a","assistant","obsolete")}}
class TestChatGPT(unittest.TestCase):
 def test_active_branch(self):
  c=o.chatgpt(sample());self.assertEqual([m["text"] for m in c["messages"]],["question","chosen"]);self.assertEqual(c["import_report"]["inactive_nodes"],1)
 def test_cycle(self):
  s=sample();s["mapping"]["a"]["parent"]="b"
  with self.assertRaises(o.Invalid):o.chatgpt(s)
 def test_missing_parent(self):
  s=sample();s["mapping"]["a"]["parent"]="missing"
  with self.assertRaises(o.Invalid):o.chatgpt(s)
 def test_no_current(self):
  s=sample();del s["current_node"]
  with self.assertRaises(o.Invalid):o.chatgpt(s)
 def test_nontext_count(self):
  s=sample();s["mapping"]["b"]["message"]["content"]["parts"].append({"asset_pointer":"fake"})
  self.assertEqual(o.chatgpt(s)["import_report"]["nontext_parts"],1)
 def test_hidden(self):
  s=sample();s["mapping"]["b"]["message"]["metadata"]={"is_visually_hidden_from_conversation":True}
  self.assertEqual(len(o.chatgpt(s)["messages"]),1)
