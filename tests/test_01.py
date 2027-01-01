import unittest
import organizer as o
class TestInput(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(o.ident("c-1"),"c-1")
 def test_bad_ids(self):
  for v in ["../x","x/y","", "a"*129, 1, "x\\y",".."]:
   with self.subTest(v=v),self.assertRaises(o.Invalid):o.ident(v)
 def test_fingerprint_stable(self):
  self.assertEqual(o.digest({"b":1,"a":"中文"}),o.digest({"a":"中文","b":1}))
 def test_fingerprint_changed(self):
  self.assertNotEqual(o.digest("old"),o.digest("new"))
 def test_duplicate_json(self):
  with self.assertRaises(o.Invalid):o.decode(b'{"id":1,"id":2}')
 def test_nonfinite(self):
  with self.assertRaises(o.Invalid):o.decode(b'{"a":NaN}')
 def test_normalized(self):
  a=o.normalize({"provider":"manual","id":"a","title":"研究","messages":[{"id":"m","role":"user","text":"hello"}]})
  self.assertEqual(a["messages"][0]["sha256"],o.digest("hello"))
 def test_duplicate_message(self):
  m={"id":"m","role":"user","text":"hello"}
  with self.assertRaises(o.Invalid):o.normalize({"provider":"manual","id":"a","title":"X","messages":[m,m]})
