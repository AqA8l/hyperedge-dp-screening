import math,time
from fractions import Fraction as F
import finite_selectors as fs
import same_law as sl
EPS=('1/2','1','2','4','8')
# A caller must supply a table factory; no historical reference loader is present.
def occ_prepared(*args):
    raise ValueError("explicit synthetic table factory required")

def need(v,msg):
    if not v:raise ValueError(msg)


def ref_context(y,k):
    out={}
    for tag,a in y.items():
        m=600 if tag=='AB' else 300
        need(len(a)>=k and all(type(v) is int and m<=v<=m*len(a) for v in a),'pooled reference')
        top=frozenset(sorted(range(len(a)),key=lambda i:(-a[i],i))[:k])
        z=sum(a[i] for i in top);bottom=sum(sorted(a)[:k])
        out[tag]=(a,top,z,bottom,m)
    return out


def score(ctx,t):
    return {tag:(sum(y[v] for v in t),sum(v in top for v in t)) for tag,(y,top,z,bot,m) in ctx.items()}


class Moments:
    def __init__(self,ctx):self.n=0;self.s={k:[0,0,0,0] for k in ctx}
    def add(self,x):
        self.n+=1
        for k,(a,b) in x.items():
            r=self.s[k];r[0]+=a;r[1]+=a*a;r[2]+=b;r[3]+=b*b
    def report(self,ctx,K,diff=False):
        out={}
        for tag,(y,top,z,bot,m) in ctx.items():
            a,b,c,d=self.s[tag];N=self.n;need(N>=2 and b*N>=a*a and d*N>=c*c,'moments')
            se1=math.sqrt((b*N-a*a)/(N*N*(N-1)))
            se2=math.sqrt((d*N-c*c)/(N*N*(N-1)))
            offset=0 if diff else m*K
            out[tag]=dict(samples=N,score_sum=a,score_square_sum=b,overlap_count_sum=c,overlap_count_square_sum=d,oracle_sum=z,worlds=m,
                 IR=a/(N*z),IR_selector_SE=se1/z,Overlap=c/(N*K),Overlap_selector_SE=se2/K,
                 excess_IR=(a/N-offset)/(z-m*K) if z>m*K else None,
                 excess_IR_selector_SE=se1/(z-m*K) if z>m*K else None,
                 additional_infections_per_seed=(a/N-offset)/(m*K),additional_infections_selector_SE=se1/(m*K))
        return out


def uniform(ctx,K):
    out={}
    for tag,(y,top,z,bot,m) in ctx.items():
        a=F(K*sum(y),len(y))
        out[tag]=dict(IR=float(a/z),Overlap=K/len(y),excess_IR=float((a-m*K)/(z-m*K)) if z>m*K else None,
                      additional_infections_per_seed=float((a-m*K)/(m*K)),evidence='ideal uniform analytic expectation conditional on reference')
    return out


def single_draw(draw,widths,rng):
    it=iter(widths);bits=0
    def word(w):
        nonlocal bits
        need(next(it,None)==w,'word schedule');bits+=w
        return rng.getrandbits(w)
    t=draw(word);need(next(it,None) is None,'word schedule incomplete')
    return t,bits


def paired_draw(p,rng):
    c=p.c;main,blank,_=fs.occ_layout(p);coin=rng.getrandbits(c.branch_bits)
    widths=(c.branch_bits,)+(main if coin else blank)
    values=[coin]+[rng.getrandbits(w) for w in widths[1:]]
    results=[]
    for mode in (1,0):
        it=iter(zip(widths,values))
        def word(w):
            a=next(it,None);need(a is not None and a[0]==w,'paired word schedule');return a[1]
        results.append(sl.draw_occ_fast(p,word,mode));need(next(it,None) is None,'paired schedule incomplete')
    return tuple(results),sum(widths)


def evaluate(j,E,y,rng,pair_factory=occ_prepared):
    n,K,B0,e=j['n'],j['K'],j['B0'],F(j['epsilon']);methods=j['methods'];L=j['draws_per_method']
    need(len(E)==j['edges'] and tuple(sorted(set(E)))==E and all(2<=len(x)<=B0 and tuple(sorted(set(x)))==x and 0<=x[0]<x[-1]<n for x in E),'graph canonical')
    ctx=ref_context(y,K);need(all(len(v)==n for v in y.values()),'reference n')
    stats={m:Moments(ctx) for m in methods};diff=Moments(ctx);bits=0;t=time.perf_counter()
    if methods==['OCC','MF']:
        p=pair_factory(n,K,B0,e,E);draw=None
    elif len(methods)==1:
        m=methods[0];mods=fs.load()
        if m=='PM':
            p=fs.make_pm(n,K,B0,e,E,mods);draw=lambda w:fs.draw_pm(p,w)
        else:
            need(m in ('HD-JOINT','HD-FASTJOINT'),'method')
            p=fs.make_ordered(fs.degree(n,E),K,e,m=='HD-FASTJOINT',mods);draw=lambda w:fs.draw_ordered(p,w)
    else:raise ValueError('method list')
    setup_s=time.perf_counter()-t;t=time.perf_counter()
    for i in range(L):
        if draw is None:
            ts,b=paired_draw(p,rng)
        else:
            v,b=single_draw(draw,p.widths,rng);ts=(v,)
        bits+=b;ss=[]
        for method,v in zip(methods,ts):
            fs.check_set(v,n,K);s=score(ctx,v);stats[method].add(s);ss.append(s)
        if len(ss)==2:
            diff.add({k:(ss[0][k][0]-ss[1][k][0],ss[0][k][1]-ss[1][k][1]) for k in ctx})
    return dict(job=j,metrics={m:stats[m].report(ctx,K) for m in methods},paired_OCC_minus_MF=diff.report(ctx,K,True) if diff.n else None,
                uniform_reference=uniform(ctx,K),internal_selector_outputs=L*len(methods),paired_draws=L if diff.n else 0,
                fair_word_bits=bits,setup_s=setup_s,evaluation_s=time.perf_counter()-t,production_draws=0,worlds_generated=0,public_release_authorized=False)

