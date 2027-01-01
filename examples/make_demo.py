"""Synthetic demo only; writes files beside this script if absent."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import organizer as o
root=Path(__file__).resolve().parent
def node(parent,role,text):
    return {"parent":parent,"message":{"author":{"role":role},"content":{"parts":[text]}}}
gpt=[{"id":"demo-gpt","title":"Harbor map indexing","current_node":"g2","mapping":{"root":{"parent":None,"message":None},"g1":node("root","user","Decision: compare the 1901 and 1910 fictional maps."),"g2":node("g1","assistant","Hypothesis: index fields may change without a change in the harbor."),"alt":node("g1","assistant","This alternate branch is not imported.")}}]
claude=[{"uuid":"demo-claude","name":"Map source follow-up","chat_messages":[{"uuid":"c1","sender":"human","text":"Fictional map A and B are listed in the toy archive."},{"uuid":"c2","sender":"assistant","text":"Next: check legends; this is not a verified historical claim."}]},{"uuid":"demo-unrelated","name":"Shopping example","chat_messages":[{"uuid":"c1","sender":"human","text":"Buy a fictional notebook."}]}]
cs=o.imports("chatgpt",gpt)+o.imports("claude",claude);src=o.sources(cs)
def member(p,c,m):return {"provider":p,"conversation_id":c,"message_id":m}
def ref(p,c,m):
    q=member(p,c,m);msg=src[(p,c,m)];return {**q,"start":0,"end":len(msg["text"]),"quote":msg["text"],"sha256":msg["sha256"]}
g=member("chatgpt","demo-gpt","g1");a=member("chatgpt","demo-gpt","g2");c=member("claude","demo-claude","c1");t=member("claude","demo-claude","c2")
projects=[{"key":"harbor-index","kind":"research","title":"Fictional harbor map indexing","members":[g,a,c,t],"notes":[{"kind":"decision","text":"Compare the fictional maps.","refs":[ref(**{"p":g["provider"],"c":g["conversation_id"],"m":g["message_id"]})]},{"kind":"argument","text":"Test differences in index fields.","refs":[ref("chatgpt","demo-gpt","g2")]},{"kind":"fact","text":"Toy archive lists map A and B (unverified claim).","refs":[ref("claude","demo-claude","c1")]},{"kind":"task","text":"Check legends.","refs":[ref("claude","demo-claude","c2")]}]},
{"key":"legend-method","kind":"research","title":"Fictional legend method study","members":[a,t],"notes":[{"kind":"task","text":"Check whether legend method merits a new study.","refs":[ref("claude","demo-claude","c2")]}]},
{"key":"map-check","kind":"task","title":"Check fictional map files","members":[t],"notes":[{"kind":"task","text":"Check legends.","refs":[ref("claude","demo-claude","c2")]}]}]
gs={p["key"]:p for p in o.groups(src,projects)}
reviews={"harbor-index":{"score":88,"reviewer":"synthetic-demo-reviewer","project_sha256":o.digest(gs["harbor-index"]),"empirical":True,"files_sufficient":True,"material_ids":["toy-map-a","toy-map-b"],"evidence_refs":[ref("claude","demo-claude","c1")]},"legend-method":{"score":75,"reviewer":"synthetic-demo-reviewer","project_sha256":o.digest(gs["legend-method"]),"empirical":False,"files_sufficient":False,"material_ids":[],"evidence_refs":[]}}
for name,value in [("chatgpt.json",gpt),("claude.json",claude),("annotations.json",{"projects":projects,"reviews":reviews,"registry":{"retired-demo":"#1","existing-demo":"#3"}})]:
    out=root/name
    if out.exists():
        if out.read_bytes()!=o.dump(value):raise SystemExit("Existing demo differs; not overwriting.")
    else:o.new_json(out,value)
