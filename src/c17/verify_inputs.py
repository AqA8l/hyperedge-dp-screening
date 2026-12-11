"""NEW_DERIVED R10: explicit-path, read-only benchmark input audit.
Not a production loader, not authorization, not a downloader. Never emits graph IDs.
Run only on authorized, stable local files; not a sandbox or race-proof filesystem guard.
"""
import argparse, hashlib, json, pathlib, stat, sys
import r10_graph as gs
import KBS_new_graph_structure_audit_R2 as r2
import KBS_public_domain_binding as bd
ROOT=pathlib.Path(__file__).resolve().parent
NEW={"W3C":"phs-email-W3C.zip","CongressFull":"congress-bills-full.tar.gz"}
def digest(b): return hashlib.sha256(b).hexdigest()
def require(ok,reason):
    if not ok: raise ValueError(reason)
def checked(path):
    p=pathlib.Path(path)
    require(p.is_absolute() and ".." not in p.parts,"ABSOLUTE_PATH_REQUIRED")
    for q in (p,*p.parents):
        s=q.lstat()
        require(not stat.S_ISLNK(s.st_mode) and not getattr(s,"st_file_attributes",0)&0x400,"LINK_PATH_REJECTED")
    require(stat.S_ISREG(p.lstat().st_mode),"REGULAR_FILE_REQUIRED")
    return p
def read_bound(path,expected):
    p=checked(path)
    require(p.stat().st_size<=512*1024*1024,"SIZE_LIMIT")
    b=p.read_bytes()
    require(digest(b)==expected,"BYTE_HASH_MISMATCH")
    return b
def schema(selection,rows):
    require(type(selection) is dict and set(selection)<=set(rows)|set(NEW),"UNKNOWN_DATASET")
    for name,sel in selection.items():
        require(type(sel) is dict and set(sel)=={"alternative","paths"},"INPUT_SCHEMA")
        paths=sel["paths"]
        alt="archive" if name in NEW else "members"
        count=1 if name in NEW else len(rows[name]["alternatives"]["members"])
        require(sel["alternative"]==alt and type(paths) is list and len(paths)==count and all(type(x) is str and pathlib.Path(x).is_absolute() for x in paths),"INPUT_SCHEMA")
def historical_graph(row,raw):
    name=row["dataset"]; b=row["binding"]
    if name=="Enron": records=gs.simplices(*raw)
    else:
        lines=[x for x in raw[0].decode("utf-8").splitlines() if x.strip()]
        style="comma" if any("," in x for x in lines) else "space"
        records=gs.edge_rows(raw[0],style)
    g=gs.main_graph(records,int(b["n"]),int(b["B0"]),row["raw_records"],int(b["edges"]))
    ch,mh=gs.check_graph(g,row["profile"],b)
    return g, ch, mh

def old_graph(row,raw):
    g,ch,mh=historical_graph(row,raw)
    return dict(n=len(g.ids),edges=len(g.edges),B0=g.B0,canonical_sha256=ch,map_sha256=mh,profile=row["profile"])
def audit(selection,rows,bind):
    schema(selection,rows)
    results=[]
    for name in [*rows,*NEW]:
        rec={"dataset":name,"status":"NOT_SUPPLIED"}
        if name in selection:
            try:
                paths=selection[name]["paths"]
                if name in NEW:
                    key=NEW[name]
                    b=read_bound(paths[0],r2.EXPECTED[key][1])
                    require(len(b)==r2.EXPECTED[key][0],"SIZE_MISMATCH")
                    got=bd.bind(r2.members(b,key.endswith(".zip")),key,bd.POLICY[key])
                    got["archive_sha256"]=digest(b)
                    require(got==bind["datasets"][key],"PUBLIC_BINDING_MISMATCH")
                    rec.update(n=got["n"],edges=got["edges"],B0=got["public_cap_proposed"],canonical_sha256=got["canonical_raw_edges_sha256"],map_sha256=got["raw_to_index_sha256"],profile="KBS_PUBLIC_REFERENCE",status="MATCH")
                else:
                    row=rows[name]
                    raw=[read_bound(path,m["sha256"]) for path,m in zip(paths,row["alternatives"]["members"])]
                    rec.update(old_graph(row,raw),status="MATCH")
            except Exception as e:
                rec.update(status="BLOCKED",error_type=type(e).__name__)
        results.append(rec)
    return {"status":"STRUCTURAL_BINDING_ONLY","matched":sum(x["status"]=="MATCH" for x in results),"datasets":results,"formal_authorized":False,"worlds_generated":0,"production_draws":0}
