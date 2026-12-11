"""A262 pure CT control; no archive or experiment orchestration."""
from fractions import Fraction as F

def need(ok,msg):
 if not ok:raise ValueError(msg)

def legal(c,edges):
 ee=[tuple(e) for e in edges]
 need(all(2<=len(e)<=c.B0 and tuple(sorted(set(e)))==e and all(type(v) is int and 0<=v<c.n for v in e) for e in ee),'edge')
 need(len(set(ee))==len(ee),'duplicate edge')
 return sorted(ee)

def pair(c,small,large,a,edges,source):
 """Each source call must provide an independent uniform word of requested width.
 One invocation per role, not per mechanism; local memoization only. No cross-call state.
 Reuse branch/rank, large retention, noise and round words across the two mechanisms.
 Independent small coins only for CT with nonzero a; zero-contribution masks integrated out.
 """
 import upstream_sampler as up
 from legacy_occ import original_sample
 ee=legal(c,edges);lg=[e for e in ee if len(e)>c.split];sm=[e for e in ee if len(e)<=c.split]
 def bits(role,i,b):
  w=source(role,i,b);need(type(w) is int and 0<=w<1<<b,'word range');return w
 branch=bits('branch',0,c.branch_bits)
 if branch==0:
  z=up.unrank(c.n,c.K,bits('rank',0,c.l+1)%c.N);return z,z
 kept=[e for i,e in enumerate(sm) if a[len(e)] and bits('small',i,c.s)>=c.den]
 # Upstream uses this exact order on the main branch. Explicit per-position width checks.
 widths=[c.branch_bits]+[c.s]*len(lg)+[c.B]*(c.n+c.K)
 tape=[branch]+[bits('large',i,c.s) for i in range(len(lg))]+[bits('noise',i,c.B) for i in range(c.n)]+[bits('round',i,c.B) for i in range(c.K)]
 def run(es,co):
  ix=0
  def word(b):
   nonlocal ix
   need(ix<len(tape) and b==widths[ix],'upstream word schedule');v=tape[ix];ix+=1;return v
  z=original_sample(c,co,large,es,1,word);need(ix==len(tape),'word schedule completeness');return z
 return run(ee,small),run(kept+lg,a)


def coefficients(c, small):
    """Exact A262 complement-thinning coefficient construction."""
    rq=F(1<<c.s,c.den)
    j=0
    while 257**(j+1)*rq.denominator<=256**(j+1)*(rq.numerator+rq.denominator):
        j+=1
    a={k:min(m,j//min(c.K,c.n-k)) if c.n>k else 0 for k,m in small.items()}
    need(all(257**(v*min(c.K,c.n-k))*rq.denominator<=256**(v*min(c.K,c.n-k))*(rq.numerator+rq.denominator) for k,v in a.items()),'CT cap')
    return a,j
