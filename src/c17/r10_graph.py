"""Exact graph-only subset of A405 r1_core; no NumPy or reference/cache loader."""
from dataclasses import dataclass
import hashlib,io,tarfile,zipfile
class GateError(ValueError): pass

def need(ok, why):
    if not ok: raise GateError(why)

def sha(b): return hashlib.sha256(b).hexdigest()

def bound(b,h,role):
    need(sha(b)==h,role+' hash mismatch');return b

def integers(b):
    try:return list(map(int,b.decode('utf-8').split()))
    except (UnicodeError,ValueError) as exc:raise GateError('invalid integer text') from exc

def edge_rows(b,style):
    need(style in ('comma','space'),'unknown source syntax')
    try:
        rows=[]
        for line in b.decode('utf-8').splitlines():
            if not line.strip():continue
            x=line.split(',') if style=='comma' else line.split()
            rows.append(tuple(map(int,x)))
        return rows
    except (UnicodeError,ValueError) as exc:raise GateError('invalid edge text') from exc

def simplices(counts,flat):
    lengths=integers(counts);seq=integers(flat)
    need(all(k>=1 for k in lengths) and sum(lengths)==len(seq),'simplex lengths')
    out=[];i=0
    for k in lengths:out.append(tuple(seq[i:i+k]));i+=k
    return out

def member(z, name):
    need(z.namelist().count(name)==1,'missing or duplicate ZIP member')
    return z.read(name)

def tar_member(b, name):
    with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as t:
        matches=[m for m in t.getmembers() if m.name==name]
        need(len(matches)==1 and matches[0].isfile(),'invalid TAR member')
        f=t.extractfile(matches[0]);need(f is not None,'unreadable TAR member');return f.read()

@dataclass(frozen=True)
class Graph:
    ids: tuple
    original_edges: tuple
    edges: tuple
    raw_records: int
    B0: int

def main_graph(raw,n,B0,expected_records,expected_edges):
    need(type(n) is int and type(B0) is int and 2<=B0<=n,'invalid public domain')
    need(len(raw)==expected_records,'raw record count')
    distinct={tuple(sorted(set(e))) for e in raw}
    es=tuple(sorted(e for e in distinct if 2<=len(e)<=B0))
    # Match A154/A162 historical preprocessing. A cap filters the source,
    # never changes dynamically according to private observed maximum.
    ids=tuple(sorted({v for e in es for v in e})); mp={v:i for i,v in enumerate(ids)}
    E=tuple(tuple(mp[v] for v in e) for e in es)
    need(len(ids)==n and len(E)==expected_edges,'canonical counts')
    return Graph(ids,es,E,len(raw),B0)

def encode_edges(es,lf):return ('\n'.join(' '.join(map(str,e)) for e in es)+ ('\n' if lf else '')).encode()

def encode_map(ids,lf):return ('\n'.join(f'{v}->{i}' for i,v in enumerate(ids))+ ('\n' if lf else '')).encode()

def graph_hashes(g,profile):
    need(profile in ('A154','A162'),'unknown canonical profile')
    lf=profile=='A154'
    # IMPORTANT: mixed archive hash refers to ORIGINAL IDs without terminal LF,
    # whereas A154 reference hashes use ZERO-BASED edges with LF.
    return sha(encode_edges(g.edges if lf else g.original_edges,lf)),sha(encode_map(g.ids,lf))

def check_graph(g,profile,ref):
    ch,mh=graph_hashes(g,profile)
    need(ch==ref['canonical_sha'] and mh==ref['map_sha'],'canonical/map hash')
    need((len(g.ids),len(g.edges),g.B0)==tuple(int(ref[k]) for k in ('n','edges','B0')),'reference dimensions')
    return ch,mh
