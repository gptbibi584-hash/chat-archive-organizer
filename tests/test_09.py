import unittest,tempfile,subprocess,sys,json
from pathlib import Path
import organizer as o
from test_04 import source
from test_05 import p
class TestCLI(unittest.TestCase):
 def command(self,*args):return subprocess.run([sys.executable,str(Path(o.__file__).resolve()),*map(str,args)],capture_output=True,text=True)
 def fixture(self,d):
  d=Path(d);src=d/"src.json";ann=d/"annotations.json";src.write_bytes(o.dump([source()]));ann.write_bytes(o.dump({"projects":[p()],"registry":{},"reviews":{}}));return src,ann
 def test_inspect(self):
  with tempfile.TemporaryDirectory() as d:
   src,ann=self.fixture(d);out=Path(d)/"inspect.json";r=self.command("inspect","--input","normalized",src,"--out",out)
   self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["conversations"][0]["id"],"c")
 def test_plan_build_verify(self):
  with tempfile.TemporaryDirectory() as d:
   src,ann=self.fixture(d);out=Path(d)/"plan.json";base=["--input","normalized",src,"--annotations",ann]
   self.assertEqual(self.command("plan",*base,"--out",out).returncode,0)
   dest=Path(d)/"archive";self.assertEqual(self.command("build",*base,"--out",dest).returncode,0)
   self.assertEqual(self.command("verify",dest).returncode,0);self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["coverage"]["messages"],2)
 def test_bad_input_no_write(self):
  with tempfile.TemporaryDirectory() as d:
   src,ann=self.fixture(d);src.write_text("not JSON");out=Path(d)/"never";r=self.command("build","--input","normalized",src,"--annotations",ann,"--out",out)
   self.assertEqual(r.returncode,2);self.assertFalse(out.exists());self.assertNotIn("not JSON",r.stderr)
 def test_existing_input_unchanged(self):
  with tempfile.TemporaryDirectory() as d:
   src,ann=self.fixture(d);before=src.read_bytes();r=self.command("inspect","--input","normalized",src,"--out",src)
   self.assertEqual(r.returncode,2);self.assertEqual(src.read_bytes(),before)
 def test_no_raw_stdout(self):
  with tempfile.TemporaryDirectory() as d:
   src,ann=self.fixture(d);r=self.command("inspect","--input","normalized",src,"--out",Path(d)/"out")
   self.assertNotIn("選擇A",r.stdout)
