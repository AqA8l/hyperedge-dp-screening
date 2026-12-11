from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb,prod
import upstream_sampler as up
from shared import prepare as prepare_occ, pair
from finite_bridge import load
from joint_exact import rate,cap_for

def require(b,m):
    if not b: raise ValueError(m)


def check_set(t,n,k):
    require(type(t) is tuple and len(t)==k and tuple(sorted(set(t)))==t and all(type(v) is int and 0<=v<n for v in t),'set output')
    return t


def degree(n,edges):
    h=[0]*n
    for e in edges:
        for v in e:h[v]+=1
    return tuple(h)


@dataclass(frozen=True)
class Ordered:
    h:tuple; k:int; top:tuple; cap:object; cutoff:int; levels:tuple; counts:tuple; ends:tuple; b:int; br:int; bu:int
    @property
    def n(self):return len(self.h)
    @property
    def widths(self):return (12,self.b,self.br,self.bu)


def radices(h,top,t,cap):
    if cap is not None and t==cap:return tuple(len(h)-i for i in range(len(top)))
    sh=sorted(h)
    return tuple(len(h)-bisect_right(sh,a-t-1)-i for i,a in enumerate(top))


def make_ordered(h,k,eps,fast,mods):
    r,_=rate(eps);p=mods[2]['profile'](len(h),k,eps,r)
    return _ordered(h,k,r,cap_for(len(h),k,r) if fast else None,p['L'],p['b'],p['br'],p['bu'])


def _ordered(h,k,r,cap,cutoff,b,br,bu):
    # Separate explicit helper for public forced-cap/cutoff tests. Production
    # parameters come only from make_ordered and frozen profile.
    h=tuple(h);n=len(h);require(0<k<n and all(type(x) is int and x>=0 for x in h),'degree domain')
    require(r>1 and cutoff>=0 and (cap is None or cap>=0),'loss domain')
    top=tuple(sorted(h,reverse=True)[:k]); hi=min(max(h)-min(h),cutoff)
    if cap is not None:hi=min(hi,cap)
    # Include the clipped endpoint only when it is actually attained and retained.
    lev=sorted({a-x for a in top for x in set(h) if 0<=a-x<=hi and (cap is None or a-x<cap)} | ({cap} if cap is not None and cap<=hi else set()))
    levels=[];counts=[];prev=0
    for t in lev:
        rr=radices(h,top,t,cap);C=prod(rr)
        require(all(x>0 for x in rr) and C>=prev,'sublevel count')
        if C>prev:levels.append(t);counts.append(C);prev=C
    require(levels and levels[0]==0,'zero level')
    L=levels[-1];a,d=r.numerator,r.denominator;weights=[d**t*a**(L-t) for t in levels]+[0]
    m=[C*(weights[i]-weights[i+1]) for i,C in enumerate(counts)];Z=sum(m);q=0;ends=[]
    for v in m:q+=v;ends.append((q<<b)//Z)
    require(ends[-1]==1<<b and all(x<=y for x,y in zip(ends,ends[1:])),'layer CDF')
    return Ordered(h,k,top,cap,cutoff,tuple(levels),tuple(counts),tuple(ends),b,br,bu)


def decode_ordered(o,t,rank):
    rr=radices(o.h,o.top,t,o.cap);require(0<=rank<prod(rr),'ordered rank')
    suf=[1]*(o.k+1)
    for i in range(o.k-1,-1,-1):suf[i]=suf[i+1]*rr[i]
    alive=bytearray(b'\x01')*o.n; out=[]
    for i,a in enumerate(o.top):
        j,rank=divmod(rank,suf[i+1]);eligible=[v for v,x in enumerate(o.h) if alive[v] and ((o.cap is not None and t==o.cap) or x>=a-t)]
        require(len(eligible)==rr[i],'radix invariant');v=eligible[j];alive[v]=0;out.append(v)
    require(rank==0,'rank remainder');return tuple(out)


def draw_ordered(o,word):
    coin,u,v,w=(word(b) for b in o.widths)
    if coin==0:return up.unrank(o.n,o.k,w%comb(o.n,o.k))
    i=bisect_right(o.ends,u);require(i<len(o.levels),'layer selection')
    return check_set(tuple(sorted(decode_ordered(o,o.levels[i],v%o.counts[i]))),o.n,o.k)


@dataclass
class PM:
    q:dict; ws:object; dp:object; I:dict; G:dict
    @property
    def widths(self):return (12,)+(self.q['b'],)*self.q['n']+(self.q['bu'],)


def make_pm(n,k,B,eps,edges,mods):
    pm,ev,_=mods;q=pm['setup'](n,k,B,eps,edges);I,G=ev['I'],ev['G'];ws,dp=I['table'](q['w'],k,q['P']);return PM(q,ws,dp,I,G)


def pm_threshold(p,i,r):
    q=p.q
    if r==0:return 0
    if r==i:return 1<<q['b']
    t,ok=p.G['threshold'](p.I['mul'](p.ws[i-1],p.dp[i-1][r-1],q['P']),p.dp[i][r],q['b']);require(ok,'PM threshold certificate');return t


def draw_pm(p,word):
    q=p.q;n,k,b=q['n'],q['K'],q['b'];coin=word(12);r=k;out=[]
    # Fixed full schedule; a blanket branch need not evaluate unused thresholds.
    for i in range(n,0,-1):
        u=word(b)
        if coin and u<pm_threshold(p,i,r):out.append(i-1);r-=1
    w=word(q['bu']);return up.unrank(n,k,w%q['N']) if not coin else check_set(tuple(reversed(out)),n,k)


def draw_occ(p,word,mode=1):
    # Single optimized arm of A281 shared.py, with unchanged retention,
    # noise, CDF and update order. No second-arm computation timed here.
    c=p.c;require(mode in (0,1),'arm')
    if word(c.branch_bits)==0:return up.unrank(c.n,c.K,word(c.l+1)%c.N)
    ke=up.Kernel(c.B);ret=[e for e in p.large if word(c.s)>=c.den]
    scores=[v-ke.noise(c.T,word(c.B)) for v in p.bg];inc=[[] for _ in range(c.n)]
    for i,e in enumerate(ret):
        for v in e:inc[v].append(i)
    us=[word(c.B) for _ in range(c.K)];hits=[0]*len(ret);ds=[p.increments[len(e)][mode] for e in ret]
    for e,d in zip(ret,ds):
        for v in e:scores[v]+=d[0]
    active=list(range(c.n));alive=bytearray(b'\x01')*c.n;out=[]
    for U in us:
        mx=max(scores[v] for v in active);w=[ke.floor(mx-scores[v]) for v in active];total=sum(w);require(total>0,'weights');cum=0
        for v,x in zip(active,w):
            cum+=x
            if ke.M*cum//total>U:break
        else:raise ValueError('CDF')
        active.remove(v);alive[v]=0;out.append(v)
        for i in inc[v]:
            h=hits[i];hits[i]+=1;change=ds[i][h+1]-ds[i][h]
            for x in ret[i]:
                if alive[x]:scores[x]+=change
    return check_set(tuple(sorted(out)),c.n,c.K)


def occ_layout(p):
    c=p.c;main=(c.s,)*len(p.large)+(c.B,)*(c.n+c.K);blank=(c.l+1,);return main,blank,(c.branch_bits+max(sum(main),sum(blank))+7)//8

