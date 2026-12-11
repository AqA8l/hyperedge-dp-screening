"""Public-only exact rational JOINT/FASTJOINT aggregate oracle. No random sampler."""
from fractions import Fraction as F
from itertools import permutations,combinations
from math import prod, factorial
from bisect import bisect_right

def loss(h,s):
    return max(a-h[j] for a,j in zip(sorted(h,reverse=True),s))

def layers(h,k,cap=None):
    """For each attained level, cumulative sequence count and per-item inclusion counts.
    cap is public, if supplied; all sequences included at cap (clipped loss).
    Counts are exact Python integers; ties retained. No private output release."""
    n=len(h); assert 1<=k<=n and all(isinstance(x,int) for x in h)
    assert cap is None or isinstance(cap,int) and cap>=0
    sh=sorted(h); top=sh[::-1][:k]; D=top[0]-sh[0]
    # Distinct nonnegative gaps. A capped last layer includes all outputs.
    levels=sorted({a-x for a in top for x in sh if a>=x and (cap is None or a-x<cap)} | {min(D,cap) if cap is not None else D})
    for t in levels:
        if cap is not None and t==cap:
            c=[n-i for i in range(k)]; first=[0]*n
        else:
            thresholds=[a-t for a in top]; neg=[-x for x in thresholds]
            c=[n-bisect_right(sh,a-1)-i for i,a in enumerate(thresholds)]
            # First row where this node qualifies; eligible rows form suffix.
            first=[bisect_right(neg,-x-1) for x in h]
        pre=[1]; suf=[1]*(k+1)
        for a in c: pre.append(pre[-1]*a)
        for i in range(k-1,-1,-1): suf[i]=suf[i+1]*(c[i]-1)
        total=pre[-1]; inc=[total-pre[i]*suf[i] for i in first]
        assert all(0<=x<=total for x in inc) and sum(inc)==k*total
        yield t,total,inc

def exact_marginals(h,k,r,cap=None):
    """r>1 rational, weight r^(-clipped loss); exact distribution marginals."""
    assert isinstance(r,F) and r>1
    p=r.denominator;q=r.numerator
    Z=0; sums=[0]*len(h); prev_t=0; prev_total=0; prev_inc=[0]*len(h)
    D=max(h)-min(h); L=min(D,cap) if cap is not None else D
    for t,total,inc in layers(h,k,cap):
        w=p**t*q**(L-t)
        Z+=(total-prev_total)*w
        for j,v in enumerate(inc): sums[j]+=(v-prev_inc[j])*w
        prev_t=t;prev_total=total;prev_inc=inc
    assert prev_total==prod(range(len(h)-k+1,len(h)+1)) and Z>0
    return [F(v,Z) for v in sums], Z, L

def rate(eps,bits=24):
    """Rational r<=exp(eps/2), upper bound from a positive Taylor tail."""
    x=F(eps)/2; term=F(1); lower=term
    for i in range(1,49): term*=x/i;lower+=term
    nxt=term*x/49
    upper=lower+nxt/(1-x/50)
    m=2**bits
    r=F((lower*m).__floor__(),m)
    assert 1<r<=lower<=upper
    return r, upper

def cap_for(n,k,r,beta=F(1,1000)):
    """Public smallest tau with r^tau >= nPk/beta. Exact integer tests."""
    target=F(prod(range(n-k+1,n+1)),1)/beta
    a,b=r.numerator,r.denominator
    def ok(t):return a**t*target.denominator>=b**t*target.numerator
    lo=0;hi=1
    while not ok(hi):hi*=2
    while hi-lo>1:
        mid=(hi+lo)//2
        if ok(mid):hi=mid
        else:lo=mid
    return hi

def exact_payoffs(h,k,r,payoffs,cap=None):
    """Group cumulative payoff sums by first eligible row; no node marginals stored.
    payoffs is list of integer vectors. Returns exact expectations, not a DP release.
    """
    n=len(h); assert 1<=k<=n and all(len(y)==n for y in payoffs)
    idx=sorted(range(n),key=h.__getitem__);sh=[h[j] for j in idx];top=sh[::-1][:k]
    pref=[]
    for y in payoffs:
        p=[0]
        for j in idx:p.append(p[-1]+y[j])
        pref.append(p)
    D=top[0]-sh[0]; L=min(D,cap) if cap is not None else D
    levels=sorted({a-x for a in top for x in sh if a>=x and a-x<L}|{L})
    Z=0;totals=[0]*len(payoffs);prevC=0;prevU=[0]*len(payoffs)
    for t in levels:
        # cut[i] = count of nodes not yet eligible at row i. cut[k]=0? no:
        # never-eligible group first=k has all nodes below final threshold.
        cut=[0]*k if cap is not None and t==cap else [bisect_right(sh,a-t-1) for a in top]
        c=[n-v-i for i,v in enumerate(cut)];pre=[1];suf=[1]*(k+1)
        for a in c:pre.append(pre[-1]*a)
        for i in range(k-1,-1,-1):suf[i]=suf[i+1]*(c[i]-1)
        C=pre[-1]
        # groups first=i occupy ascending score positions [cut[i], previous cut), with previous cut=n initially.
        U=[]
        for p in pref:
            u=0;hi=n
            for i,lo in enumerate(cut):
                u+=(C-pre[i]*suf[i])*(p[hi]-p[lo]);hi=lo
            U.append(u)
        w=r.denominator**t*r.numerator**(L-t)
        Z+=(C-prevC)*w
        for j,u in enumerate(U):totals[j]+=(u-prevU[j])*w
        prevC=C;prevU=U
    assert prevC==prod(range(n-k+1,n+1)) and Z>0
    return [F(v,Z) for v in totals],Z
