import unittest,time
import organizer as o
class TestScale(unittest.TestCase):
 def test_500_conversations_5000_messages(self):
  cs=[];members=[]
  for i in range(500):
   c=o.normalize({"provider":"synthetic","id":f"c{i}","title":"研究對話","messages":[{"id":f"m{j}","role":"user" if j%2==0 else "assistant","text":f"Synthetic conversation {i} message {j}"} for j in range(10)]})
   cs.append(c);members.append({"provider":"synthetic","conversation_id":f"c{i}","message_id":"m0"})
  p={"key":"topic","title":"Synthetic topic","kind":"research","members":members,"notes":[]}
  st=time.monotonic();l=o.plan(cs,[p],{},{});files=o.render(l,cs)
  self.assertEqual(l["coverage"]["messages"],5000);self.assertEqual(l["coverage"]["assigned_messages"],500);self.assertEqual(l["coverage"]["unassigned_messages"],4500)
  self.assertEqual(sum(k.startswith("archive/") for k in files),500);self.assertEqual(len(files),504)
  self.assertEqual(o.digest(l),o.digest(o.plan(list(reversed(cs)),[p],{},{})))
  print(f"synthetic benchmark: 500 conversations, 5000 messages, {len(files)} files, {time.monotonic()-st:.3f}s (not production benchmark)")
