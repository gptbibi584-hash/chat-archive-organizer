import unittest,tempfile
from pathlib import Path
import organizer as o
from test_02 import sample as gpt
from test_03 import sample as claude
class TestMultiProvider(unittest.TestCase):
 def test_same_id_cross_provider(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/"gpt.json";b=Path(d)/"claude.json";a.write_bytes(o.dump([gpt()]));b.write_bytes(o.dump([claude()]))
   cs,rc=o.load_many_with_receipts([("chatgpt",a),("claude",b)])
   self.assertEqual([o.key(c) for c in cs],[("chatgpt","c"),("claude","c")])
   self.assertEqual(len(o.render(o.plan(cs,[],{},{}),cs)),4)
 def test_duplicate_input_refused(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/"gpt.json";a.write_bytes(o.dump([gpt()]))
   with self.assertRaises(o.Invalid):o.load_many([("chatgpt",a),("chatgpt",a)])
 def test_receipts_independent_of_input_order(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/"gpt.json";b=Path(d)/"claude.json";a.write_bytes(o.dump([gpt()]));b.write_bytes(o.dump([claude()]))
   x=[("chatgpt",a),("claude",b)]
   self.assertEqual(o.load_many_with_receipts(x),o.load_many_with_receipts(list(reversed(x))))
