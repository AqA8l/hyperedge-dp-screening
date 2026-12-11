#!/usr/bin/env python3
"""Independent local evaluation; deterministic research RNG, not a DP release CLI.
The user supplies legally acquired, canonical zero-based edges and public parameters.
Outputs aggregate metrics only, never node identities or reference arrays.
"""
import argparse, hashlib, json, random
from fractions import Fraction as F
from pathlib import Path
import propagation as sw
import evaluation as ev
import public_tables as tables
import finite_selectors as fs
import same_law as sl

def need(ok,msg):
    if not ok: raise ValueError(msg)

def rng(seed,*parts):
    return random.Random(int.from_bytes(hashlib.sha256(json.dumps([seed,*parts],separators=(',',':')).encode()).digest(),'big'))

def read_graph(p,n,B0):
    raw=Path(p).read_bytes();es=tuple(tuple(map(int,line.split())) for line in raw.decode('utf-8').splitlines() if line.strip())
    need(tuple(sorted(set(es)))==es and all(2<=len(e)<=B0 and tuple(sorted(set(e)))==e and 0<=e[0]<e[-1]<n for e in es),'canonical edges required; no automatic remapping or cap estimation')
    return es

def reference(n,E,seed):
    inc=sw.incidence(n,E);out={}
    for tag in ('A','B'):
        s=[0]*n
        for j in range(300):
            rows,_=sw.contacts(n,E,inc,rng(seed,'reference',tag,j));x=sw.scc_counts(rows);s=[a+b for a,b in zip(s,x)]
        out[tag]=s
    out['AB']=[a+b for a,b in zip(out['A'],out['B'])];return out

def cutoff_compare(n,K,B0,eps,E,y,seed,L):
    arms={t:tables.prepare(n,K,B0,eps,E,t) for t in (25,50,100)};c=arms[50].c
    need(all((p.c.B,p.c.T,p.c.s,p.c.den,p.c.l)==(c.B,c.T,c.s,c.den,c.l) for p in arms.values()),'shared schedule')
    ctx=ev.ref_context(y,K);stats={t:ev.Moments(ctx) for t in arms};diff={t:ev.Moments(ctx) for t in (25,100)}
    for i in range(L):
        r=rng(seed,'cutoff',i);coin=r.getrandbits(c.branch_bits);out={}
        if coin:
            edge_words={e:r.getrandbits(c.s) for e in arms[25].large};noise_steps=[r.getrandbits(c.B) for _ in range(n+K)]
        else:tail=r.getrandbits(c.l+1)
        for t,p in arms.items():
            vals=[(c.branch_bits,coin)]+([(c.s,edge_words[e]) for e in p.large]+[(c.B,x) for x in noise_steps] if coin else [(c.l+1,tail)])
            it=iter(vals)
            def word(w):
                v=next(it,None);need(v is not None and v[0]==w,'word schedule');return v[1]
            out[t]=ev.score(ctx,sl.draw_occ_fast(p,word,1));need(next(it,None) is None,'word schedule end');stats[t].add(out[t])
        for t in diff:diff[t].add({v:(a-out[50][v][0],b-out[50][v][1]) for v,(a,b) in out[t].items()})
    return {'arm_means':{t:s.report(ctx,K) for t,s in stats.items()},'contrasts_vs_50':{t:s.report(ctx,K,True) for t,s in diff.items()},'triples':L,'internal_outputs':3*L,'inference':'descriptive; selector-only SE; not a replay of the registered simultaneous intervals'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--graph',required=True);p.add_argument('--n',type=int,required=True);p.add_argument('--k',type=int,required=True);p.add_argument('--cap',type=int,required=True);p.add_argument('--epsilon',required=True,choices=ev.EPS);p.add_argument('--seed',type=int,required=True);p.add_argument('--draws',type=int,default=1024);p.add_argument('--method',choices=['PM','OCC-MF','HD-JOINT','HD-FASTJOINT','cutoffs'],required=True);a=p.parse_args();need(__debug__,'assertions must be enabled');n,K,B0,eps=a.n,a.k,a.cap,F(a.epsilon);need(0<K<n and 2<=B0<=min(512,n) and a.draws>=2,'public domain and at least two draws');E=read_graph(a.graph,n,B0)
    if a.method in ('OCC-MF','cutoffs'):
        for t in ((25,50,100) if a.method=='cutoffs' else (50,)):need(tables.key(n,K,B0,eps,t) in tables.bank(),'unsupported frozen profile')
    if a.method=='PM':need(B0<=50,'direct-PM evaluation limited to small-cap branch in this driver')
    y=reference(n,E,a.seed)
    if a.method=='cutoffs':res=cutoff_compare(n,K,B0,eps,E,y,a.seed,a.draws)
    else:
        methods=['OCC','MF'] if a.method=='OCC-MF' else [a.method];job=dict(graph='local-input',n=n,K=K,B0=B0,edges=len(E),epsilon=str(eps),methods=methods,draws_per_method=a.draws)
        res=ev.evaluate(job,E,y,rng(a.seed,'selection',a.method),tables.prepare);res.pop('setup_s');res.pop('evaluation_s');res['worlds_generated']=600
    print(json.dumps({'status':'INDEPENDENT_LOCAL_EVALUATION','method':a.method,'n':n,'K':K,'B0':B0,'epsilon':str(eps),'reference_worlds':600,'internal_result':res,'production_draws':0,'public_release_authorized':False},indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
