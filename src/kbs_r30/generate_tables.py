from fractions import Fraction as F
from functools import lru_cache
import math
import mpmath as mp
G=F(1,4096)

@lru_cache(None)
def lepow(j,r):return 257**j*r.denominator<=256**j*r.numerator


def balanced(w,J):
    den=sum(w);assert den>0 and w[-1]>=0 and all(a>=b>=0 for a,b in zip(w,w[1:]))
    qr=[divmod(J*x,den) for x in w];a=[x for x,y in qr];r=J-sum(a);assert 0<=r<len(a)
    for i in sorted(range(len(qr)),key=lambda i:(-qr[i][1],i))[:r]:a[i]+=1
    assert sum(a)==J and a[-1]>=0 and all(x>=y>=0 for x,y in zip(a,a[1:])) and all(abs(x*den-J*y)<den for x,y in zip(a,w))
    out=[0]
    for x in a:out.append(out[-1]+x)
    return out


def config(n,K,B0,eps,pm):
    N=math.comb(n,K);l=(N-1).bit_length();Rlo=pm['rval'](eps)
    if eps==4:s,den,star=10,19,F(54)
    elif eps==8:s,den,star=20,355,F(2980)
    else:s=20;den=math.ceil(F(1<<s)/Rlo);star=F(1<<s,den)
    R=F(1<<s,den);assert 1<R<=star<=Rlo
    T=178*(l+16+(4*n-1).bit_length());A=n*(T+1)+2*K*n;B=l+16+(2*A-1).bit_length()
    tau=F(1,1<<(l+16));d=F(n,1<<(T//178))+F(A,1<<B);u=F((1<<(l+1))//N,1<<(l+1));assert d<=tau and u>=F(1,2*N)
    if eps>=4:assert (1-G)*(1+R)*tau<=G*(star-1)*F(1,2*N)
    else:assert (1-G)*(1+R)*d<=G*(R-1)*u
    return dict(n=n,K=K,B0=B0,eps=str(eps),s=s,den=den,l=l,B=B,T=T,Rq=str(R),Rstar=str(star),repair_load=float((1-G)*(1+R)*d/(G*(star-1)*u)))


def tables(c,prec):
    n,K,B0=c['n'],c['K'],c['B0'];Rq=F(c['Rq'])
    with mp.workdps(prec):
        R=mp.mpf(Rq.numerator)/Rq.denominator;alpha=mp.log1p(R);lb=mp.log(mp.mpf(257)/256);ee=mp.log(R);p=1-1/R;sm={};lg={}
        t=[alpha*mp.log1p((R-1)*h/K)/ee/lb for h in range(K+1)];wmf=[int(mp.floor((b-a)*10**30)) for a,b in zip(t,t[1:])]
        for k in range(2,51):
            a=1/mp.mpf(min(k,K));pk=min(p,(R-1)/mp.expm1(alpha*k*a));m=max(0,int(mp.floor(alpha*a*pk/lb)))
            while not lepow(k*m,Rq):m-=1
            assert m>=0;sm[str(k)]=m
        for k in range(51,B0+1):
            u=min(k,K);r=min(k,(n+K-1)//K);J=int(mp.floor(t[u]))
            while not lepow(J,1+Rq):J-=1
            lg[str(k)]=[balanced(wmf[:u],J),balanced([math.comb(k-h-1,r-1) for h in range(u)],J)]
    return sm,lg


def validate(c,sm,lg):
    R=F(c['Rq']);K=c['K'];B0=c['B0'];assert set(sm)=={str(k) for k in range(2,51)} and set(lg)=={str(k) for k in range(51,B0+1)}
    for k,m in sm.items():assert type(m) is int and m>=0 and lepow(int(k)*m,R)
    for k,(a,b) in lg.items():
        assert len(a)==len(b)==min(int(k),K)+1 and a[0]==b[0]==0 and a[-1]==b[-1] and lepow(a[-1],1+R)
        for x in (a,b):
            d=[v-u for u,v in zip(x,x[1:])];assert all(type(y) is int for y in x) and d[-1]>=0 and all(u>=v>=0 for u,v in zip(d,d[1:]))

