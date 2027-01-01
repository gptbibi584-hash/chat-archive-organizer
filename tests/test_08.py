import unittest,tempfile
from pathlib import Path
import organizer as o
from test_04 import source
from test_05 import p
class TestFilesystem(unittest.TestCase):
 def test_build_verify(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"new";files=o.render(o.plan([source()],[p()],{},{}),[source()])
   o.build_new(path,files);self.assertEqual(o.verify(path)["files"],len(files))
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/"keep").write_text("old")
   with self.assertRaises(o.Invalid):o.build_new(p,{"#0/ledger.json":b"x"})
   self.assertEqual((p/"keep").read_text(encoding="utf-8"),"old")
 def test_tamper(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"new";o.build_new(path,{"#0/ledger.json":b"x"});(path/"#0/ledger.json").write_bytes(b"y")
   with self.assertRaises(o.Invalid):o.verify(path)
 def test_extra_file(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"new";o.build_new(path,{"#0/ledger.json":b"x"});(path/"other").write_bytes(b"x")
   with self.assertRaises(o.Invalid):o.verify(path)
 def test_reject_traversal(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"new"
   with self.assertRaises(o.Invalid):o.build_new(path,{"../outside":b"x"})
   self.assertFalse(path.exists())
 def test_missing_file(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"new";o.build_new(path,{"#0/ledger.json":b"x"});(path/"#0/ledger.json").unlink()
   with self.assertRaises(o.Invalid):o.verify(path)
 def test_symlink(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/"new";o.build_new(path,{"#0/ledger.json":b"x"});q=path/"#0/ledger.json";q.unlink()
   try:q.symlink_to(Path(d)/"absent")
   except OSError:self.skipTest("no symlink privilege")
   with self.assertRaises(o.Invalid):o.verify(path)
