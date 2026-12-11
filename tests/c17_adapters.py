import io
import json
from pathlib import Path
import tempfile
import zipfile
import convert_bound_graph as c
import r10_graph as g


def rejects(fn):
    try:
        fn()
    except (ValueError,OSError):
        return
    raise AssertionError("invalid conversion accepted")


with tempfile.TemporaryDirectory() as d:
    root=Path(d).resolve()
    raw=b"40 20\n10 20 30\n30 10 20\n"
    p=root/"input.txt"
    p.write_bytes(raw)
    sel={"alternative":"members","paths":[str(p)]}
    def row(profile):
        a=profile=="A154"
        return dict(dataset="Senate",raw_records=3,profile=profile,
            binding=dict(n=4,B0=3,edges=2,canonical_sha=g.sha(b"0 1 2\n1 3\n" if a else b"10 20 30\n20 40"),
                         map_sha=g.sha(b"10->0\n20->1\n30->2\n40->3"+(b"\n" if a else b""))),
            alternatives={"members":[{"sha256":g.sha(raw)}]})
    for name,lf in (("A154",b"\n"),("A162",b"")):
        out=root/(name+".txt")
        pins={"Senate":row(name)}
        meta=c.convert("Senate",sel,pins,{},out)
        assert out.read_bytes()==b"0 1 2\n1 3"+lf and meta["indexed_sha256"]==g.sha(out.read_bytes())
        rejects(lambda: c.convert("Senate",sel,pins,{},out))
    p.write_bytes(raw+b"11 20\n")
    out=root/"bad.txt"
    rejects(lambda: c.convert("Senate",sel,pins,{},out))
    assert not out.exists()
    rejects(lambda: c.destination(c.ROOT/"never-create.txt"))
    rejects(lambda: c.destination(Path("relative.txt")))
    # Exercise the new-domain ZIP branch with synthetic members and toy-only pins.
    z=io.BytesIO()
    with zipfile.ZipFile(z,"w") as handle:
        handle.writestr("email-W3C.txt","1 2 3\n3 2 1\n3 4\n4")
        handle.writestr("addresses-email-W3C.txt","a\nb\nc\nd")
        handle.writestr("core-email-W3C.txt","1")
    toy=z.getvalue()
    key=c.NEW["W3C"]
    c.archives.EXPECTED[key]=(len(toy),g.sha(toy))
    c.domains.POLICY[key]=dict(n=4,raw=4,edges=2,incidences=5,maxsize=3,large=0,cap=3)
    p.write_bytes(toy)
    b=c.domains.bind(c.archives.members(toy,True),key,c.domains.POLICY[key])
    b["archive_sha256"]=g.sha(toy)
    sel={"alternative":"archive","paths":[str(p)]}
    c.convert("W3C",sel,{}, {key:c.binding_digest(b)}, out)
    assert out.read_bytes()==b"0 1 2\n2 3"
    rejects(lambda: c.normalize("W3C",sel,{}, {key:"0"*64}))
print(json.dumps({"status":"PASS","historical_round_trips":2,"new_zip_round_trips":1,"negative_paths":6,"real_graphs":0}))
