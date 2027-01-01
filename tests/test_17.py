import unittest,tempfile,json
from pathlib import Path
import organizer as o
from test_04 import source
from test_05 import p
class TestPathSecurity(unittest.TestCase):
 def test_windows_filename_title_never_used(self):
  g=p();g["title"]="CON: <研究>/\\?*"
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"中文 檔案";files=o.render(o.plan([source()],[g],{},{}),[source()]);o.build_new(dest,files)
   self.assertTrue(all("CON" not in k for k in files))
 def test_malicious_manifest(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"new";o.build_new(dest,{"#0/ledger.json":b"x"})
   m=dest/"manifest.json";v=json.loads(m.read_text(encoding="utf-8"));v["files"]["../secret"]={"bytes":1,"sha256":"0"*64};m.write_bytes(o.dump(v))
   with self.assertRaises(o.Invalid):o.verify(dest)
 def test_empty_extra_directory(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"new";o.build_new(dest,{"#0/ledger.json":b"x"});(dest/"unexpected").mkdir()
   with self.assertRaises(o.Invalid):o.verify(dest)
 def test_incomplete_marker(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"new";o.build_new(dest,{"#0/ledger.json":b"x"});(dest/"INCOMPLETE").write_text("marker")
   with self.assertRaises(o.Invalid):o.verify(dest)
