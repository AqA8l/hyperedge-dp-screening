"""NEW_DERIVED: synthetic input-contract tests only."""
import json,tempfile,pathlib,hashlib,sys,io,zipfile,tarfile,stat
from types import SimpleNamespace
from unittest.mock import patch
import verify_inputs as v
import r10_graph as gs
import KBS_public_domain_binding as bd
import KBS_new_graph_structure_audit_R2 as r2
checks=[]
def check(name,ok):
    if not ok: raise AssertionError(name)
    checks.append(name)
def sha(b):return hashlib.sha256(b).hexdigest()
with tempfile.TemporaryDirectory() as d:
    root=pathlib.Path(d).resolve()
    # Independent expected serialization: original ids 10,20,30,40;
    # duplicate member, duplicate edge, singleton and over-cap edge removed.
    records=[(30,20,10,10),(20,10,30),(40,20),(10,),(10,20,30,40)]
    raw=b"30 20 10 10\n20 10 30\n40 20\n10\n10 20 30 40\n"
    path=root/"members.txt";path.write_bytes(raw)
    for profile,chtext,mtext in [
        ("A154",b"0 1 2\n1 3\n",b"10->0\n20->1\n30->2\n40->3\n"),
        ("A162",b"10 20 30\n20 40",b"10->0\n20->1\n30->2\n40->3")]:
        row=dict(dataset="Toy",raw_records=5,profile=profile,binding=dict(n="4",B0="3",edges="2",canonical_sha=sha(chtext),map_sha=sha(mtext)),alternatives={"members":[{"sha256":sha(raw)}]})
        rows={"Toy":row}
        mp={"Toy":{"alternative":"members","paths":[str(path)]}}
        result=v.audit(mp,rows,{})
        check(profile+"_exact_canonical",result["matched"]==1 and result["datasets"][0]["canonical_sha256"]==sha(chtext))
        check(profile+"_map",result["datasets"][0]["map_sha256"]==sha(mtext))
        path.write_bytes(raw+b"\n")
        check(profile+"_byte_mismatch",v.audit(mp,rows,{})["datasets"][0]["status"]=="BLOCKED")
        path.write_bytes(raw)
        wrong=json.loads(json.dumps(rows));wrong["Toy"]["binding"]["canonical_sha"]="0"*64
        check(profile+"_canonical_mismatch",v.audit(mp,wrong,{})["datasets"][0]["status"]=="BLOCKED")
    # paired nverts/simplices and mismatch rejection
    counts=b"3\n3\n2\n1\n4\n"; flat=b"30 20 10 20 10 30 40 20 10 10 20 30 40"
    (root/"counts").write_bytes(counts);(root/"flat").write_bytes(flat)
    erow=dict(row,dataset="Enron",alternatives={"members":[{"sha256":sha(counts)},{"sha256":sha(flat)}]})
    em={"Enron":{"alternative":"members","paths":[str(root/"counts"),str(root/"flat")]}}
    check("paired_members",v.audit(em,{"Enron":erow},{})["matched"]==1)
    check("swapped_members",v.audit({"Enron":{"alternative":"members","paths":list(reversed(em["Enron"]["paths"]))}},{"Enron":erow},{})["matched"]==0)
    for bad in [
        {"Unknown":{"alternative":"members","paths":[str(path)]}},
        {"Toy":{"alternative":"archive","paths":[str(path)]}},
        {"Toy":{"alternative":"members","paths":["relative.txt"]}},
        {"Toy":{"alternative":"members","paths":[]}},
        {"Toy":{"alternative":"members","paths":[str(path)],"extra":0}},
    ]:
        try:v.schema(bad,rows)
        except ValueError: check("schema_rejection_"+str(len(checks)),True)
        else:raise AssertionError("schema accepted")
    check("absent_files_not_pass",v.audit({},rows,{})["matched"]==0)
    link=root/"link"
    try:
        link.symlink_to(path)
    except OSError as error:
        if getattr(error,"winerror",None)!=1314:
            raise
        original=pathlib.Path.lstat
        def link_stat(candidate):
            return SimpleNamespace(st_mode=stat.S_IFLNK) if candidate==link else original(candidate)
        with patch.object(pathlib.Path,"lstat",link_stat):
            check("link_rejection_simulated_windows_1314",v.audit({"Toy":{"alternative":"members","paths":[str(link)]}},rows,{})["matched"]==0)
    else:
        check("link_rejection",v.audit({"Toy":{"alternative":"members","paths":[str(link)]}},rows,{})["matched"]==0)
    # New archive parser: independently derived toy domain; not the pinned W3C/Congress bytes.
    toy=[(1,2,3),(3,2,1),(3,4),(4,)]
    pol=dict(n=4,raw=4,edges=2,incidences=5,maxsize=3,large=0,cap=3)
    expected=bd.build_domain(toy,pol)
    check("new_domain_raw_hash",expected["canonical_raw_edges_sha256"]==sha(b"1 2 3\n3 4"))
    check("new_domain_index_hash",expected["canonical_index_edges_sha256"]==sha(b"0 1 2\n2 3"))
    check("new_domain_roster_hash",expected["raw_id_roster_sha256"]==sha(b"1\n2\n3\n4"))
    for kind in ["zip","tar"]:
        stream=io.BytesIO()
        if kind=="zip":
            with zipfile.ZipFile(stream,"w") as z:z.writestr("folder/toy.txt",b"1 2 3\n3 4")
        else:
            with tarfile.open(fileobj=stream,mode="w:gz") as t:
                b=b"1 2 3\n3 4";m=tarfile.TarInfo("folder/toy.txt");m.size=len(b);t.addfile(m,io.BytesIO(b))
        check(kind+"_in_memory_read",r2.pick(r2.members(stream.getvalue(),kind=="zip"),{"toy.txt"})==b"1 2 3\n3 4")
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w") as z:z.writestr("../escape",b"x")
    try:r2.members(stream.getvalue(),True)
    except ValueError:check("unsafe_archive_member_rejection",True)
    else:raise AssertionError("unsafe archive accepted")
    # No real archive available/authorized in this run: wrong bytes must fail prior to parse.
    check("new_wrong_bytes_blocked",v.audit({"W3C":{"alternative":"archive","paths":[str(path)]}},rows,{})["datasets"][1]["status"]=="BLOCKED")
print(json.dumps({"status":"PUBLIC_SYNTHETIC_CHECKS_PASS","checks":len(checks),"names":checks,"real_graphs_read":0},indent=2))
