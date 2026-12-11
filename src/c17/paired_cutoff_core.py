"""R11 paired fixed-reference arithmetic; caller provides graph, references and word source."""
import json
import math
import time
from fractions import Fraction as F
import finite_selectors as fs
import same_law as sl
import evaluation as u
from cutoff_tables import CUTS,L,gt,make_tables,check
from legacy_occ import original_sample

def prepare(cutoff_tables,edges):
    arms={}
    for tau in CUTS:
        h=cutoff_tables[str(tau)];q=h['config']
        assert q['split']==tau
        c=fs.up.Config(q['id'],q['n'],q['K'],q['B0'],q['B'],q['T'],q['s'],q['den'],q['l'],split=tau)
        S={int(k):v for k,v in h['small'].items()};J={int(k):v for k,v in h['large'].items()}
        check(q,tau,S,J)
        arms[tau]=fs.prepare_occ(c,S,J,edges)
    c=arms[50].c
    assert all((x.c.n,x.c.K,x.c.B0,x.c.B,x.c.T,x.c.s,x.c.den,x.c.l)==(c.n,c.K,c.B0,c.B,c.T,c.s,c.den,c.l) for x in arms.values())
    return arms

def draw_triple(arms,rng,verify=False,forced=None):
    c=arms[50].c
    coin=rng.getrandbits(c.branch_bits) if forced is None else forced
    if coin:
        # Distinct independent edge-role words on the union of eligible edges.
        edgewords={e:rng.getrandbits(c.s) for e in arms[25].large}
        noise=[rng.getrandbits(c.B) for _ in range(c.n)]
        steps=[rng.getrandbits(c.B) for _ in range(c.K)]
        tail=None
    else:
        edgewords={};noise=[];steps=[];tail=rng.getrandbits(c.l+1)
    out={}
    for tau,p in arms.items():
        values=[(c.branch_bits,coin)]
        if coin:
            values += [(c.s,edgewords[e]) for e in p.large]+[(c.B,x) for x in noise+steps]
        else:values += [(c.l+1,tail)]
        def run(fn):
            it=iter(values)
            def word(w):
                q=next(it,None);assert q is not None and q[0]==w and 0<=q[1]<1<<w
                return q[1]
            t=fn(word);assert next(it,None) is None
            return fs.check_set(t,c.n,c.K)
        out[tau]=run(lambda w:sl.draw_occ_fast(p,w,1))
        if verify:
            assert out[tau]==run(lambda w:fs.draw_occ(p,w,1))
            assert out[tau]==run(lambda w:original_sample(p.c,
                # reconstruct original small/large tables at call site below
                verify[tau][0],verify[tau][1],verify[tau][2],1,w))
    return out

def ceil_sqrt_fraction(x,scale=10**12):
    # integer outward rounding of sqrt(x)
    assert x>=0
    a,b=x.numerator*scale*scale,x.denominator
    q=math.isqrt(a//b)
    if q*q*b<a:q+=1
    return F(q,scale)

def ci(sum_,sq,N,den,range_half):
    assert N==L and N*sq>=sum_*sum_
    mean=F(sum_,N*den)
    var=F(N*sq-sum_*sum_,N*(N-1)*den*den)
    # one-tail alpha=.05/160; log(2/alpha_tail)=log(6400)<9
    # each difference lies in [-range_half,range_half].
    rad=ceil_sqrt_fraction(18*var/N)+42*range_half/(N-1)
    lo=max(-range_half,mean-rad);hi=min(range_half,mean+rad)
    return dict(mean=float(mean),se=float(ceil_sqrt_fraction(var/N)),lower_fraction=str(lo),upper_fraction=str(hi),
                lower=float(lo),upper=float(hi))

def evaluate(job,table,edges,y,rng):
    assert len(edges)==job['edges'] and tuple(sorted(set(edges)))==edges
    assert job['triples']==L
    arms=prepare(table,edges);c=arms[50].c
    assert (c.n,c.K,c.B0)==(job['n'],job['K'],job['B0'])
    assert set(y)=={'A','B','AB'} and all(len(a)==c.n for a in y.values())
    assert all(a+b==s for a,b,s in zip(y['A'],y['B'],y['AB']))
    ctx=u.ref_context(y,c.K)
    stats={tau:u.Moments(ctx) for tau in CUTS};diff={tau:u.Moments(ctx) for tau in (25,100)}
    start=time.perf_counter()
    for _ in range(L):
        outs=draw_triple(arms,rng)
        vals={tau:u.score(ctx,t) for tau,t in outs.items()}
        for tau in CUTS:stats[tau].add(vals[tau])
        for tau in (25,100):
            diff[tau].add({k:(a-vals[50][k][0],b-vals[50][k][1]) for k,(a,b) in vals[tau].items()})
    result={tau:stats[tau].report(ctx,c.K) for tau in CUTS}
    contrasts={}
    for tau in (25,100):
        report=diff[tau].report(ctx,c.K,True)
        a,b,d,e=diff[tau].s['AB'];_,_,Z,bot,m=ctx['AB']
        contrasts[tau]=dict(metrics=report,AB_IR_interval=ci(a,b,L,Z,F(Z-bot,Z)),AB_Overlap_interval=ci(d,e,L,c.K,F(min(c.K,c.n-c.K),c.K)))
    return dict(job=job,arms=result,contrasts=contrasts,large_edges={t:len(p.large) for t,p in arms.items()},
                internal_outputs=3*L,triples=L,worlds_generated=0,elapsed_s=time.perf_counter()-start,public_release_authorized=False)

def public_test():
    import random
    n,K,B0=106,5,105
    E=tuple(sorted({tuple(range(k)) for k in (2,25,26,50,51,100,101,105)}|{tuple(range(1,27)),tuple(range(3,54))}))
    pm,_,_=fs.load()
    count=0
    for eps in (F(1),F(4)):
        cfg=gt.config(n,K,B0,eps,pm)
        table={};verify={}
        for tau in CUTS:
            sm,lg=make_tables(cfg,tau,65);check(cfg,tau,sm,lg)
            table[str(tau)]=dict(config=dict(cfg,id='public',split=tau),small=sm,large=lg)
            verify[tau]=(sm,lg,E)
        arms=prepare(table,E)
        rng=random.Random(517)
        for i in range(12):
            out=draw_triple(arms,rng,verify,forced=0 if i==0 else 1 if i==1 else None)
            if i==0:assert len(set(out.values()))==1
            count+=3
    # exact moments/interval edge cases (not a real run)
    for s,q in ((0,0),(1024,1024),(-1024,1024)):
        a=ci(s,q,L,1,F(1));assert F(a['lower_fraction'])<=F(s,L)<=F(a['upper_fraction'])
    print(json.dumps(dict(public_same_word_arm_paths=count,implementations=3,interval_checks=3,real_graphs=0,real_draws=0)))

if __name__=='__main__':public_test()
