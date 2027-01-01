"""Research conversation ledger, original implementation."""

import argparse, hashlib, json, re, sys, os
from pathlib import Path
from collections import Counter
VERSION="0.1.0-preview"
MAX_BYTES=64*1024*1024
MAX_TEXT=1024*1024
class Invalid(ValueError): pass
def require(cond,msg):
    if not cond: raise Invalid(msg)
def obj(v):
    require(isinstance(v,dict),"expected object"); return v
def arr(v):
    require(isinstance(v,list),"expected array"); return v
def ident(v):
    require(isinstance(v,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}",v) is not None,"invalid identifier")
    return v
def txt(v,limit=MAX_TEXT):
    require(isinstance(v,str) and len(v)<=limit,"invalid text or length")
    require(not any(0xD800<=ord(c)<=0xDFFF or c=="\x00" for c in v),"invalid text character")
    return v
def canonical(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def digest(v): return hashlib.sha256(canonical(v)).hexdigest()
def bytes_digest(v): return hashlib.sha256(v).hexdigest()
def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key"); d[k]=v
    return d
def decode(b):
    require(len(b)<=MAX_BYTES,"input exceeds 64 MiB")
    def bad(_): raise Invalid("nonfinite JSON")
    try: return json.loads(b.decode("utf-8-sig"),object_pairs_hook=unique_pairs,parse_constant=bad)
    except (UnicodeError,json.JSONDecodeError,RecursionError,ValueError) as e: raise Invalid("invalid JSON") from e
def read_json(p):
    require(p.is_file() and not p.is_symlink(),"input must be explicit regular file")
    with p.open("rb") as f: return decode(f.read(MAX_BYTES+1))
def attachment(a):
    a=obj(a)
    return {"name":txt(a.get("name","unnamed"),512),"status":"not-read"}
def normalize(c):
    c=obj(c); p=ident(c.get("provider")); i=ident(c.get("id")); title=txt(c.get("title","Untitled"),4096)
    ms=[]; seen=set()
    for m in arr(c.get("messages")):
        m=obj(m); mid=ident(m.get("id")); require(mid not in seen,"duplicate message ID"); seen.add(mid)
        role=m.get("role"); require(role in ("user","assistant"),"only visible user or assistant messages")
        t=txt(m.get("text")); ats=[attachment(a) for a in arr(m.get("attachments",[]))]
        ms.append({"id":mid,"role":role,"text":t,"sha256":digest(t),"attachments":ats})
    return {"provider":p,"id":i,"title":title,"messages":ms}

def chatgpt(v):
    v=obj(v); mapping=obj(v.get("mapping")); curr=ident(v.get("current_node")); path=[]; seen=set()
    while curr is not None:
        require(curr in mapping and curr not in seen,"broken or cyclic active branch")
        seen.add(curr); n=obj(mapping[curr]); path.append((curr,n))
        curr=n.get("parent")
        if curr is not None: ident(curr)
    messages=[]; skipped=nontext=0
    for mid,n in reversed(path):
        m=n.get("message")
        if m is None: continue
        m=obj(m); role=obj(m.get("author",{})).get("role"); meta=obj(m.get("metadata",{}) or {})
        if role not in ("user","assistant") or meta.get("is_visually_hidden_from_conversation") is True or m.get("recipient","all") not in ("all",None):
            skipped+=1; continue
        c=obj(m.get("content",{})); parts=arr(c.get("parts",[])); visible=[]
        for part in parts:
            if isinstance(part,str): visible.append(txt(part))
            else: nontext+=1
        at=[]
        for a in arr(meta.get("attachments",[]) or []):
            if isinstance(a,dict): at.append({"name":a.get("name","unnamed")})
            else: nontext+=1
        messages.append({"id":mid,"role":role,"text":"\n".join(visible),"attachments":at})
    out=normalize({"provider":"chatgpt","id":v.get("id"),"title":v.get("title") or "Untitled","messages":messages})
    out["import_report"]={"active_nodes":len(path),"inactive_nodes":len(mapping)-len(path),"skipped_messages":skipped,"nontext_parts":nontext,"coverage":"active-visible-branch-only"}
    return out

def claude(v):
    v=obj(v); messages=[]; nontext=skipped=0
    for m in arr(v.get("chat_messages")):
        m=obj(m); sender=m.get("sender")
        if sender not in ("human","assistant"):
            skipped+=1; continue
        parts=[]; raw=m.get("content")
        if isinstance(raw,list) and raw:
            for p in raw:
                if isinstance(p,dict) and p.get("type")=="text":
                    parts.append(txt(p.get("text")))
                else: nontext+=1
        if not parts: parts=[txt(m.get("text",""))]
        ats=[]
        for a in arr(m.get("attachments",[]) or []):
            a=obj(a); ats.append({"name":a.get("file_name",a.get("name","unnamed"))})
        messages.append({"id":m.get("uuid"),"role":"user" if sender=="human" else "assistant","text":"\n".join(parts),"attachments":ats})
    out=normalize({"provider":"claude","id":v.get("uuid"),"title":v.get("name") or "Untitled","messages":messages})
    out["import_report"]={"nontext_parts":nontext,"skipped_messages":skipped,"coverage":"visible-text-only"}
    return out
def key(c): return (c["provider"],c["id"])
def imports(fmt,data):
    parser={"normalized":normalize,"chatgpt":chatgpt,"claude":claude}.get(fmt)
    require(parser is not None,"unsupported format")
    out=[]; seen=set()
    for v in arr(data):
        c=parser(v); require(key(c) not in seen,"duplicate conversation identity"); seen.add(key(c)); out.append(c)
    return sorted(out,key=key)

def sources(cs):
    out={}
    for c in cs:
        for m in c["messages"]:
            k=(*key(c),m["id"]); require(k not in out,"duplicate source message"); out[k]=m
    # Reject even identical empty conversations via identity
    require(len({key(c) for c in cs})==len(cs),"duplicate conversation identity")
    return out
def source_key(r):
    r=obj(r); return (ident(r.get("provider")),ident(r.get("conversation_id")),ident(r.get("message_id")))
def resolve(src,r):
    k=source_key(r); require(k in src,"unknown source message"); m=src[k]
    require(r.get("sha256")==m["sha256"],"stale source fingerprint")
    a,b=r.get("start"),r.get("end"); require(type(a) is int and type(b) is int and 0<=a<b<=len(m["text"]),"invalid quotation span")
    quote=txt(r.get("quote"),4096); require(m["text"][a:b]==quote,"quote does not match exact source span")
    return {"provider":k[0],"conversation_id":k[1],"message_id":k[2],"sha256":m["sha256"],"start":a,"end":b,"quote":quote,"role":m["role"]}

NOTE_TYPES=("decision","conclusion","argument","fact","task")
def groups(src,projects):
    result=[]; seen=set()
    for p in arr(projects):
        p=obj(p); k=ident(p.get("key")); require(k not in seen,"duplicate project key"); seen.add(k)
        kind=p.get("kind"); require(kind in ("research","task"),"invalid project kind")
        title=txt(p.get("title"),4096); require(title.strip(),"empty project title")
        members=set()
        for m in arr(p.get("members")):
            sk=source_key(m); require(sk in src,"unknown project member"); members.add(sk)
        require(bool(members),"project needs members")
        notes=[]; nd=set()
        for n in arr(p.get("notes",[])):
            n=obj(n); nk=n.get("kind"); require(nk in NOTE_TYPES,"unknown note category")
            t=txt(n.get("text"),4096); require(t.strip(),"empty note")
            refs=[]
            for r in arr(n.get("refs")):
                require(source_key(r) in members,"note reference is outside project membership")
                refs.append(resolve(src,r))
            require(bool(refs),"note needs anchored source")
            if nk=="decision": require(any(r["role"]=="user" for r in refs),"decision needs user source; assistant proposal is not decision")
            refs=sorted({digest(r):r for r in refs}.values(),key=lambda r:(source_key(r),r["start"],r["end"]))
            note={"kind":nk,"text":t,"refs":refs,"status":"annotated-not-fact-verified"}
            h=digest(note)
            if h not in nd: notes.append(note); nd.add(h)
        result.append({"key":k,"kind":kind,"title":title,"members":[{"provider":a,"conversation_id":b,"message_id":c,"sha256":src[(a,b,c)]["sha256"],"record_sha256":digest(src[(a,b,c)])} for a,b,c in sorted(members)],"notes":sorted(notes,key=lambda n:(NOTE_TYPES.index(n["kind"]),digest(n)))})
    return sorted(result,key=lambda p:p["key"])

def gate(g,rv,src):
    if rv is None: return ("review-needed",None)
    rv=obj(rv); score=rv.get("score")
    require(type(score) is int and 0<=score<=100,"score must be integer 0-100")
    require(txt(rv.get("reviewer"),256).strip(),"reviewer declaration required")
    if rv.get("project_sha256")!=digest(g): return ("stale-review",None)
    ev=arr(rv.get("evidence_refs")); members={source_key(m) for m in g["members"]}
    for r in ev:
        require(source_key(r) in members,"evidence reference outside project")
        resolve(src,r)
    material=[ident(m) for m in arr(rv.get("material_ids"))]
    require(type(rv.get("empirical")) is bool and type(rv.get("files_sufficient")) is bool,"review declaration flags must be boolean")
    if score>=80 and rv["empirical"] and rv["files_sufficient"] and ev and material: return ("eligible-declared",score)
    return ("hold-insufficient",score)
def assign(gs,registry,reviews,src):
    registry=dict(obj(registry)); reviews=obj(reviews); used=set()
    for k,v in registry.items():
        ident(k); require(isinstance(v,str) and re.fullmatch(r"[#@][1-9][0-9]{0,8}",v) is not None,"invalid registry label")
        require(v not in used,"duplicate registry label"); used.add(v)
    require(set(reviews)<=set(g["key"] for g in gs),"review for unknown project")
    rows=[]
    for g in sorted(gs,key=lambda x:x["key"]):
        k=g["key"]; prefix="#" if g["kind"]=="research" else "@"
        state,score=gate(g,reviews.get(k),src) if prefix=="#" else ("task",None)
        label=registry.get(k)
        if label: require(label.startswith(prefix),"project kind changed; explicit migration required")
        if not label and (state in ("eligible-declared","task")):
            n=1
            while f"{prefix}{n}" in used: n+=1
            label=f"{prefix}{n}"; registry[k]=label;used.add(label)
        rv=reviews.get(k)
        assessment=None
        if prefix=="#" and rv is not None and state!="stale-review":
            assessment={field:rv[field] for field in ("score","reviewer","project_sha256","empirical","files_sufficient","material_ids","evidence_refs")}
        rows.append({**g,"label":label,"gate":state,"score":score,"project_sha256":digest(g),"assessment":assessment})
    return {"registry":registry,"projects":rows}

def plan(cs,projects,registry,reviews):
    src=sources(cs); gs=groups(src,projects); assigned=assign(gs,registry,reviews,src)
    counts=Counter(source_key(m) for g in assigned["projects"] for m in g["members"])
    conv_assigned={(a,b) for a,b,c in counts}
    coverage={"conversations":len(cs),"messages":len(src),"assigned_messages":len(counts),"unassigned_messages":len(src)-len(counts),"multi_project_messages":sum(v>1 for v in counts.values()),"archive_only_conversations":sum(key(c) not in conv_assigned for c in cs),"empty_conversations":sum(not c["messages"] for c in cs)}
    return {**assigned,"coverage":coverage,"unassigned":[{"provider":a,"conversation_id":b,"message_id":c} for a,b,c in sorted(set(src)-set(counts))],"source_catalog":[{"provider":c["provider"],"id":c["id"],"title":c["title"],"sha256":digest(c),"import_report":c.get("import_report",{"coverage":"normalized-user-supplied"})} for c in sorted(cs,key=key)]}
def dump(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False).encode("utf-8")+b"\n"
def safe_line(t):
    import unicodedata
    return " ".join("".join(c if unicodedata.category(c) not in ("Cc","Cf") else (" " if c.isspace() else f"[U+{ord(c):04X}]") for c in t).split())
def digest_text(g):
    lines=[f'{g["label"] or "candidate"} | {safe_line(g["title"])}',f'gate: {g["gate"]} (review declarations, not validation of research truth)',f'project: {g["key"]} | sha256: {g["project_sha256"]}',"Notes are source-anchored annotations; proposals, conclusions and facts require human verification."]
    for kind in NOTE_TYPES:
        lines.append(f"\n[{kind}]")
        notes=[n for n in g["notes"] if n["kind"]==kind]
        if not notes: lines.append("(not recorded)")
        for n in notes[:3]:
            t=safe_line(n["text"]); ref=n["refs"][0]
            lines.append(f'- {t[:160]}{"…" if len(t)>160 else ""} [{ref["provider"]}/{ref["conversation_id"]}/{ref["message_id"]}:{ref["start"]}-{ref["end"]}; +{len(n["refs"])-1} refs]')
        if len(notes)>3: lines.append(f"... {len(notes)-3} additional notes in ledger.json")
    return ("\n".join(lines)+"\n").encode("utf-8")
def render(ledger,cs):
    files={"#0/ledger.json":dump(ledger),"#0/registry.json":dump(ledger["registry"])}
    for c in sorted(cs,key=key):
        name=digest(list(key(c))); files[f"archive/{name}.json"]=dump(c)
    for g in ledger["projects"]:
        folder=g["label"] or "candidates/"+digest(g["key"])
        files[f"{folder}/digest.txt"]=digest_text(g)
        files[f"{folder}/ledger.json"]=dump(g)
    return files

import stat
OUTPUT_PATH=re.compile(r"(?:#0/(?:ledger|registry)\.json|archive/[0-9a-f]{64}\.json|(?:[#@][1-9][0-9]{0,8}|candidates/[0-9a-f]{64})/(?:digest\.txt|ledger\.json))")
def validate_rel(p): require(isinstance(p,str) and OUTPUT_PATH.fullmatch(p) is not None,"unsafe output path")
def build_new(path,files):
    path=Path(path)
    require(not os.path.lexists(path),"output must not exist")
    require(path.parent.is_dir(),"output parent must exist")
    for k,b in files.items():
        validate_rel(k); require(isinstance(b,bytes) and len(b)<=MAX_BYTES,"output exceeds limit")
    path.mkdir(mode=0o700)
    marker=path/"INCOMPLETE";marker.write_text("Not verified.\n",encoding="utf-8")
    manifest={}
    for k,b in sorted(files.items()):
        out=path/k;out.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        with os.fdopen(os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f: f.write(b)
        manifest[k]={"sha256":bytes_digest(b),"bytes":len(b)}
    with os.fdopen(os.open(path/"manifest.json",os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f:f.write(dump({"version":VERSION,"files":manifest}))
    marker.unlink()
    return verify(path)
def verify(path):
    path=Path(path);require(path.is_dir() and not path.is_symlink(),"invalid output directory")
    require(not os.path.lexists(path/"INCOMPLETE"),"incomplete output")
    manifest=obj(read_json(path/"manifest.json")); m=obj(manifest.get("files"))
    require(manifest.get("version")==VERSION,"manifest version mismatch")
    for k,v in m.items():
        validate_rel(k);v=obj(v);size=v.get("bytes")
        require(type(size) is int and 0<=size<=MAX_BYTES,"invalid manifest size")
        require(isinstance(v.get("sha256"),str) and re.fullmatch(r"[0-9a-f]{64}",v["sha256"]) is not None,"invalid manifest hash")
    actual=set();expected_dirs={parent.as_posix() for k in m for parent in Path(k).parents if parent.as_posix()!="."}
    for root,dirs,names in os.walk(path,followlinks=False):
        for n in dirs:
            q=Path(root)/n;require(not q.is_symlink(),"symlink directory in archive");require(q.relative_to(path).as_posix() in expected_dirs,"unlisted archive directory")
        for n in names:
            q=Path(root)/n;rel=q.relative_to(path).as_posix();require(stat.S_ISREG(q.lstat().st_mode),"nonregular archive file")
            if rel=="manifest.json":continue
            require(rel in m,"unlisted archive file");actual.add(rel)
            require(q.stat().st_size==m[rel]["bytes"],"archive byte count mismatch")
            h=hashlib.sha256()
            with q.open("rb") as f:
                for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
            require(h.hexdigest()==m[rel]["sha256"],"archive hash mismatch")
    require(actual==set(m),"missing archive files")
    return {"files":len(actual),"status":"integrity-matches-manifest-not-authenticity"}

def new_json(path,v):
    path=Path(path);require(not os.path.lexists(path),"output must not exist")
    b=dump(v);require(len(b)<=MAX_BYTES,"output exceeds 64 MiB")
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f:f.write(b)
def load_many_with_receipts(specs):
    require(1<=len(specs)<=16,"one to sixteen explicit input files required")
    cs=[]; receipts=[]; total=0
    for fmt,name in specs:
        p=Path(name);require(p.is_file() and not p.is_symlink(),"input must be regular explicit file")
        with p.open("rb") as f: raw=f.read(MAX_BYTES-total+1)
        total+=len(raw);require(total<=MAX_BYTES,"total input exceeds 64 MiB")
        receipts.append({"format":fmt,"bytes":len(raw),"sha256":bytes_digest(raw)})
        cs.extend(imports(fmt,decode(raw)))
    sources(cs)
    return sorted(cs,key=key),sorted(receipts,key=lambda r:(r["format"],r["sha256"]))
def load_many(specs): return load_many_with_receipts(specs)[0]
def main(argv=None):
    parser=argparse.ArgumentParser(description="Local, source-anchored research chat archive. Never uploads or deletes sources.")
    parser.add_argument("--version",action="version",version=VERSION)
    sub=parser.add_subparsers(dest="cmd",required=True)
    for name in ("inspect","plan","build"):
        p=sub.add_parser(name);p.add_argument("--input",action="append",nargs=2,metavar=("FORMAT","FILE"),required=True);p.add_argument("--out",required=True,type=Path)
        if name!="inspect":p.add_argument("--annotations",required=True,type=Path)
    p=sub.add_parser("verify");p.add_argument("path",type=Path);p.add_argument("--input",action="append",nargs=2,metavar=("FORMAT","FILE"));p.add_argument("--annotations",type=Path)
    p=sub.add_parser("diff");p.add_argument("old",type=Path);p.add_argument("new",type=Path);p.add_argument("--out",required=True,type=Path)
    a=parser.parse_args(argv)
    try:
        if a.cmd=="verify":
            require(bool(a.input)==bool(a.annotations),"replay requires both inputs and annotations")
            if not a.input: print(json.dumps(verify(a.path)));return 0
            cs,receipts=load_many_with_receipts(a.input)
            ann=obj(read_json(a.annotations));ledger=plan(cs,ann.get("projects",[]),ann.get("registry",{}),ann.get("reviews",{}));ledger["input_receipts"]=receipts
            print(json.dumps(replay_verify(a.path,render(ledger,cs))));return 0
        if a.cmd=="diff":
            new_json(a.out,delta(read_json(a.old),read_json(a.new)));print("Comparison saved.");return 0
        cs,receipts=load_many_with_receipts(a.input)
        if a.cmd=="inspect":
            new_json(a.out,{"version":VERSION,"conversations":cs,"input_receipts":receipts});print(json.dumps({"conversations":len(cs),"messages":len(sources(cs))}));return 0
        ann=obj(read_json(a.annotations));ledger=plan(cs,ann.get("projects",[]),ann.get("registry",{}),ann.get("reviews",{}))
        ledger["input_receipts"]=receipts
        if a.cmd=="plan":new_json(a.out,ledger)
        else:build_new(a.out,render(ledger,cs))
        print(json.dumps(ledger["coverage"]));return 0
    except Invalid as e:
        print("Rejected: "+str(e),file=sys.stderr);return 2
    except (OSError,RecursionError,UnicodeError,ValueError,TypeError,OverflowError):
        print("Rejected: file or input processing error; no source files intentionally modified.",file=sys.stderr);return 2

def delta(old,new):
    def index(ledger):
        ledger=obj(ledger); projects={}
        for row in arr(ledger.get("projects")):
            row=obj(row);k=ident(row.get("key"));h=row.get("project_sha256")
            require(k not in projects and isinstance(h,str) and re.fullmatch(r"[0-9a-f]{64}",h) is not None,"invalid prior project ledger")
            projects[k]=(h,digest({f:row.get(f) for f in ("gate","score","assessment","label")}))
        return projects,obj(ledger.get("registry"))
    a,ar=index(old);b,br=index(new); both=set(a)&set(b)
    def source_index(l):
        out={}
        for c in arr(l.get("source_catalog")):
            c=obj(c);k=(ident(c.get("provider")),ident(c.get("id")));h=c.get("sha256")
            require(k not in out and isinstance(h,str) and re.fullmatch(r"[0-9a-f]{64}",h) is not None,"invalid source catalog")
            out[k]=h
        return out
    c,d=source_index(old),source_index(new)
    return {"added_projects":sorted(set(b)-set(a)),"missing_projects":sorted(set(a)-set(b)),"unchanged_projects":sorted(k for k in both if a[k][0]==b[k][0]),"revised_projects":sorted(k for k in both if a[k][0]!=b[k][0]),"assessment_changed":sorted(k for k in both if a[k][1]!=b[k][1]),"sources_added":[list(k) for k in sorted(set(d)-set(c))],"sources_missing":[list(k) for k in sorted(set(c)-set(d))],"sources_revised":[list(k) for k in sorted(set(c)&set(d)) if c[k]!=d[k]],"registry_conflicts":sorted(k for k in ar if ar[k]!=br.get(k)),"status":"comparison-only-no-deletions"}

def replay_verify(path,expected):
    verify(path)
    m=obj(read_json(Path(path)/"manifest.json"))["files"]
    require(set(m)==set(expected),"replay file inventory differs")
    for rel,b in expected.items():
        require(m[rel]=={"bytes":len(b),"sha256":bytes_digest(b)},"replay content differs")
    return {"files":len(expected),"status":"matches-recomputed-input"}

if __name__ == "__main__": sys.exit(main())
