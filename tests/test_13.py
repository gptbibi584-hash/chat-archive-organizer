import unittest,tempfile,json
from pathlib import Path
import organizer as o
from test_04 import source
from test_05 import p
class TestReplay(unittest.TestCase):
 def test_replay(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"new";files=o.render(o.plan([source()],[p()],{},{}),[source()]);o.build_new(dest,files)
   self.assertEqual(o.replay_verify(dest,files)["status"],"matches-recomputed-input")
 def test_manifest_rewritten_cannot_fool_replay(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"new";files={"#0/ledger.json":b"original"};o.build_new(dest,files)
   q=dest/"#0/ledger.json";q.write_bytes(b"modified")
   m=dest/"manifest.json";v=json.loads(m.read_text(encoding="utf-8"));v["files"]["#0/ledger.json"]={"bytes":8,"sha256":o.bytes_digest(b"modified")};m.write_bytes(o.dump(v))
   self.assertEqual(o.verify(dest)["files"],1)
   with self.assertRaises(o.Invalid):o.replay_verify(dest,files)
 def test_input_hash_records_exact_file(self):
  with tempfile.TemporaryDirectory() as d:
   q=Path(d)/"s.json";q.write_bytes(o.dump([source()]))
   cs,rc=o.load_many_with_receipts([("normalized",q)])
   self.assertEqual(rc[0]["sha256"],o.bytes_digest(q.read_bytes()))
   self.assertNotIn(str(q),str(rc))
