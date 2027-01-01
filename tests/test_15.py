import unittest
import organizer as o
from test_04 import source
from test_05 import p
class TestTextSafety(unittest.TestCase):
 def test_control_chars_escaped_in_digest(self):
  s=p();s["title"]="Fake\u001b[31m\u202e name";s["notes"][0]["text"]="x\u001b]0;title\u0007"
  ledger=o.plan([source()],[s],{},{});files=o.render(ledger,[source()])
  digest=next(v.decode() for k,v in files.items() if k.endswith("digest.txt"))
  self.assertNotIn("\u001b",digest);self.assertNotIn("\u202e",digest);self.assertNotIn("\u0007",digest)
 def test_original_remains(self):
  s=p();s["notes"][0]["text"]="x\u202e"
  g=o.plan([source()],[s],{},{});self.assertEqual(g["projects"][0]["notes"][0]["text"],"x\u202e")
 def test_digest_bounded(self):
  s=p();s["notes"]=[{**s["notes"][0],"text":f"note{i} "+"x"*2000} for i in range(30)]
  g=o.plan([source()],[s],{},{});d=o.digest_text(g["projects"][0]).decode()
  self.assertIn("27 additional notes",d);self.assertLess(len(d),2500)
