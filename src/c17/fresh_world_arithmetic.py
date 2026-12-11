"""A161 exact-rational arithmetic, without storage, stage orchestration or sampling."""
from fractions import Fraction as F
from math import isqrt
from functools import lru_cache

STAGES=(256,1024,4096,16384)
NODE=F(1,1922400)
OTHER=F(1,25600)
BITS=64

def require(ok,msg):
    if not ok: raise ValueError(msg)

def log_upper(x):
    x=F(x); require(x>=1,'log domain')
    k=0
    while x>=2: x/=2; k+=1
    def series(y):
        z=(y-1)/(y+1); z2=z*z; term=z; s=F(0)
        for i in range(48):
            s+=2*term/(2*i+1); term*=z2
        return s+2*term/(97*(1-z2))
    u=k*series(F(2))+series(x)
    return F(-((-u.numerator*(1<<BITS))//u.denominator),1<<BITS)

def sqrt_upper(x):
    x=F(x); require(x>=0,'sqrt domain')
    q=x.numerator*(1<<(2*BITS)); d=x.denominator
    a=isqrt(q//d)
    if a*a*d<q: a+=1
    return F(a,1<<BITS)

def stats(s,ss,m):
    require(m>=2,'sample size')
    v=F(m*ss-s*s,m*(m-1)); require(v>=0,'negative variance')
    return F(s,m),sqrt_upper(v)

def eb(sd,width,m,delta):
    t=log_upper(2/delta)
    return sd*sqrt_upper(2*t/m)+7*width*t/(3*(m-1))

def validate(D,X,n,K,L):
    require(len(D)==len(X)==L and L in STAGES,'stage shape')
    for d,x in zip(D,X):
        require(len(d)==len(x)==n,'row shape')
        require(all(type(v) is int and -1<=v<=1 for v in d),'D entries')
        require(sum(d)==0 and sum(abs(v) for v in d)<=2*min(K,n-K),'D support')
        require(all(type(v) is int and 1<=v<=n for v in x),'X entries')

def analyze(D,X,n,K):
    L=len(D); require(1<=K<n,'K'); validate(D,X,n,K,L)
    ds=list(map(sum,zip(*D))); xs=list(map(sum,zip(*X)))
    dss=[sum(v*v for v in c) for c in zip(*D)]
    xss=[sum(v*v for v in c) for c in zip(*X)]
    mu=[F(x,L) for x in xs]; dbar=[F(x,L) for x in ds]
    lo=[]; hi=[]; sdd=[]
    for v in range(n):
        _,sd=stats(xs[v],xss[v],L); r=eb(sd,n-1,L,NODE)
        lo.append(max(F(1),mu[v]-r)); hi.append(min(F(n),mu[v]+r))
        sdd.append(stats(ds[v],dss[v],L)[1])
    yp=[sum(a*b for a,b in zip(ds,x)) for x in X]
    zp=[sum(a*b for a,b in zip(xs,d)) for d in D]
    center,sd=stats(sum(yp),sum(y*y for y in yp),L); center/=L; sd/=L
    rx=eb(sd,(n-1)*sum(map(abs,dbar)),L,OTHER)
    boxlo=sum(min(a*l,a*u) for a,l,u in zip(dbar,lo,hi)); boxhi=sum(max(a*l,a*u) for a,l,u in zip(dbar,lo,hi))
    pmin=max(center-rx,boxlo); pmax=min(center+rx,boxhi)
    require(pmin<=pmax,'empty projection')
    s0=stats(sum(zp),sum(z*z for z in zp),L)[1]/L
    robust=s0+sum(max(m-l,u-m)*s for m,l,u,s in zip(mu,lo,hi,sdd))
    C=sum(sorted(hi,reverse=True)[:K])-sum(sorted(lo)[:K])
    rd=eb(robust,2*C,L,OTHER)
    low,high=pmin-rd,pmax+rd
    return {'low':low,'high':high,'center':center,'projection_radius':rx,'selector_radius':rd,'lo':lo,'hi':hi,'status':'POSITIVE' if low>0 else 'NEGATIVE' if high<0 else 'INCONCLUSIVE' if L==STAGES[-1] else 'CONTINUE'}
