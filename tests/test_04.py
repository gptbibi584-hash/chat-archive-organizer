import unittest
import organizer as o
def source():return o.normalize({"provider":"manual","id":"c","title":"T","messages":[{"id":"m","role":"user","text":"選擇A；待核資料。"},{"id":"m2","role":"assistant","text":"proposal"}]})
def ref():return {"provider":"manual","conversation_id":"c","message_id":"m","sha256":o.digest("選擇A；待核資料。"),"start":0,"end":3,"quote":"選擇A"}
class TestReferences(unittest.TestCase):
 def test_exact(self):
  s=o.sources([source()]);self.assertEqual(o.resolve(s,ref())["role"],"user")
 def test_stale(self):
  r=ref();r["sha256"]="0"*64
  with self.assertRaises(o.Invalid):o.resolve(o.sources([source()]),r)
 def test_wrong_span(self):
  r=ref();r["start"]=1
  with self.assertRaises(o.Invalid):o.resolve(o.sources([source()]),r)
 def test_missing(self):
  r=ref();r["message_id"]="absent"
  with self.assertRaises(o.Invalid):o.resolve(o.sources([source()]),r)
 def test_range_bool(self):
  r=ref();r["start"]=False
  with self.assertRaises(o.Invalid):o.resolve(o.sources([source()]),r)
 def test_source_collision(self):
  with self.assertRaises(o.Invalid):o.sources([source(),source()])
