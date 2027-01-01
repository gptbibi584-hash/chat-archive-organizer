import unittest, tempfile, os
from pathlib import Path
import organizer as o
from test_02 import sample
from test_04 import source,ref
from test_05 import p
from test_06 import group,review
class TestHardening(unittest.TestCase):
 def test_internal_recipient(self):
  s=sample();s["mapping"]["b"]["message"]["recipient"]="tool"
  self.assertEqual(len(o.chatgpt(s)["messages"]),1)
 def test_review_declaration_retained(self):
  g=group();rv=review(g);x=o.assign([g],{},{"p":rv},o.sources([source()]))
  self.assertEqual(x["projects"][0]["assessment"]["material_ids"],["doc-1"])
  self.assertEqual(x["projects"][0]["assessment"]["evidence_refs"][0]["quote"],"選擇A")
 def test_attachment_changes_fingerprint(self):
  a=source();b=source();b["messages"][0]["attachments"]=[{"name":"new.pdf","status":"not-read"}]
  self.assertNotEqual(o.digest(o.groups(o.sources([a]),[p()])[0]),o.digest(o.groups(o.sources([b]),[p()])[0]))
 @unittest.skipIf(os.name=="nt","POSIX permissions only")
 def test_private_file_permissions(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/"new.json";o.new_json(dest,{"private":"synthetic"});self.assertEqual(dest.stat().st_mode&0o777,0o600)
 def test_plan_contains_review_source_fingerprint(self):
  g=group();rv=review(g);x=o.assign([g],{},{"p":rv},o.sources([source()]))
  self.assertEqual(x["projects"][0]["assessment"]["project_sha256"],o.digest(g))
