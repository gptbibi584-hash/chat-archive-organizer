import unittest
import organizer as o
def sample():return {"uuid":"c","name":"T","chat_messages":[{"uuid":"m1","sender":"human","text":"question","attachments":[{"file_name":"x.pdf","path":"/not/read"}]},{"uuid":"m2","sender":"assistant","content":[{"type":"text","text":"answer"},{"type":"tool_use","name":"tool"}]}]}
class TestClaude(unittest.TestCase):
 def test_import(self):
  c=o.claude(sample());self.assertEqual([m["text"] for m in c["messages"]],["question","answer"])
 def test_attachments(self):
  c=o.claude(sample());self.assertEqual(c["messages"][0]["attachments"],[{"name":"x.pdf","status":"not-read"}])
 def test_nontext(self):
  self.assertEqual(o.claude(sample())["import_report"]["nontext_parts"],1)
 def test_duplicate_conversation(self):
  with self.assertRaises(o.Invalid):o.imports("claude",[sample(),sample()])
 def test_multi_provider_id(self):
  one={"provider":"chatgpt","id":"same","title":"X","messages":[]};two={**one,"provider":"claude"}
  self.assertEqual(len(o.imports("normalized",[one,two])),2)
 def test_no_tool_text(self):
  s=sample();s["chat_messages"].append({"uuid":"tool","sender":"tool","text":"ignore"})
  self.assertEqual(o.claude(s)["import_report"]["skipped_messages"],1)
