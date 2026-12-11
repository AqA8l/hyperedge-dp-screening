"""R11 public response table construction for artificial verification."""
import math
from fractions import Fraction as F
import mpmath as mp
import generate_tables as gt

G = F(1,4096)
GRAPHS = (('Algebra',423,128,980),('Geometry',580,256,888),('Senate',294,128,21721),('Music',1106,128,686),('CongressFull',1718,512,104039))
CUTS = (25,50,100)
L = 1024

def make_tables(c,tau,prec):
    n,K,B0=c['n'],c['K'],c['B0'];Rq=F(c['Rq'])
    if not 2<=tau<B0:raise ValueError('cutoff')
    with mp.workdps(prec):
        R=mp.mpf(Rq.numerator)/Rq.denominator
        alpha=mp.log1p(R);lb=mp.log(mp.mpf(257)/256);ee=mp.log(R);p=1-1/R
        t=[alpha*mp.log1p((R-1)*h/K)/ee/lb for h in range(K+1)]
        wmf=[int(mp.floor((b-a)*10**30)) for a,b in zip(t,t[1:])]
        sm={};lg={}
        for k in range(2,tau+1):
            a=1/mp.mpf(min(k,K));pk=min(p,(R-1)/mp.expm1(alpha*k*a))
            m=max(0,int(mp.floor(alpha*a*pk/lb)))
            while not gt.lepow(k*m,Rq):m-=1
            sm[k]=m
        for k in range(tau+1,B0+1):
            u=min(k,K);r=min(k,(n+K-1)//K);J=int(mp.floor(t[u]))
            while not gt.lepow(J,1+Rq):J-=1
            lg[k]=[gt.balanced(wmf[:u],J),gt.balanced([math.comb(k-h-1,r-1) for h in range(u)],J)]
    return sm,lg

def check(c,tau,sm,lg):
    R=F(c['Rq']);star=F(c['Rstar']);K=c['K'];B0=c['B0'];n=c['n'];N=math.comb(n,K)
    d=F(n,1<<(c['T']//178))+F(n*(c['T']+1)+2*K*n,1<<c['B'])
    u=F((1<<(c['l']+1))//N,1<<(c['l']+1))
    assert 1<R<=star and d<=F(1,1<<(c['l']+16))
    assert (1-G)*(1+R)*d<=G*(star-1)*u
    assert set(sm)==set(range(2,tau+1)) and set(lg)==set(range(tau+1,B0+1))
    for k,m in sm.items():assert type(m) is int and m>=0 and gt.lepow(k*m,R)
    for k,(a,b) in lg.items():
        assert len(a)==len(b)==min(k,K)+1 and a[0]==b[0]==0 and a[-1]==b[-1] and gt.lepow(a[-1],1+R)
        for x in (a,b):
            inc=[v-u for u,v in zip(x,x[1:])]
            assert all(type(v) is int for v in x) and inc[-1]>=0 and all(u>=v>=0 for u,v in zip(inc,inc[1:]))
    return float((1-G)*(1+R)*d/(G*(star-1)*u))
