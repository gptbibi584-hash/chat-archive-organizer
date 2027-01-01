import unittest
import organizer as o
from test_04 import source
from test_05 import p
class TestMalformed(unittest.TestCase):
 def test_fuzz_structural_mutations(self):
  bads=[None,False,True,0,1.5,"",[],{},[{}],{"x":1}]
  paths=[("provider",),("id",),("title",),("messages",),("messages",0,"id"),("messages",0,"role"),("messages",0,"text"),("messages",0,"attachments")]
  import copy
  count=0
  # Each accepted mutation must still re-normalize; malformed fields reject explicitly.
  for path in paths:
   for bad in bads:
    s=copy.deepcopy(source());target=s
    for part in path[:-1]:target=target[part]
    target[path[-1]]=bad
    try:
     out=o.normalize(s)
     self.assertEqual(o.normalize(out),out)
    except o.Invalid:pass
    count+=1
  self.assertEqual(count,80)
 def test_group_mutations(self):
  import copy
  count=0
  for field in ("key","kind","title","members","notes"):
   for v in [None,False,0,{},[],[{}],"../x",""]:
    q=copy.deepcopy(p());q[field]=v
    try:
     g=o.groups(o.sources([source()]),[q]);self.assertEqual(len(g),1)
    except o.Invalid:pass
    count+=1
  self.assertEqual(count,40)
 def test_untrusted_attachment_paths_not_loaded(self):
  s=source();s["messages"][0]["attachments"]=[{"name":"ignore.pdf","path":"../secret"}]
  self.assertEqual(o.normalize(s)["messages"][0]["attachments"],[{"name":"ignore.pdf","status":"not-read"}])
