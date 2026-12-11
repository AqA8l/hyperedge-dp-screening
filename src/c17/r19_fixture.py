"""Cross-check original R11 aggregate reporter using invented reference counts and
predetermined sets, not a graph or randomized selector. Requires frozen R11 unpacked.
Do NOT run on real data or use fixture as experimental results.
"""
import sys,json
from pathlib import Path
from fractions import Fraction as F
from replay_r11 import PLAN,TABLES,L,CUTS,load_plan
import paired_cutoff_core as p
def fixture():
    u=p.u;results=[];bottom={}
    for j in load_plan():
     n,k=j['n'],j['K'];a=[300+(v*7)%61 for v in range(n)];b=[300+(v*11)%73 for v in range(n)];y={'A':a,'B':b,'AB':[x+z for x,z in zip(a,b)]};ctx=u.ref_context(y,k)
     stats={t:u.Moments(ctx) for t in CUTS};diff={t:u.Moments(ctx) for t in ('25','100')}
     # Two deterministic slot patterns, repeated. No RNG/graph/selector.
     for s in (0,1):
      vals={t:u.score(ctx,[(int(t)+s*17+i*2)%n for i in range(k)]) for t in CUTS}
      for _ in range(L//2):
       for t in CUTS:stats[t].add(vals[t])
       for t in diff:diff[t].add({v:(x-vals['50'][v][0],z-vals['50'][v][1]) for v,(x,z) in vals[t].items()})
     arms={t:x.report(ctx,k) for t,x in stats.items()};con={};_,_,Z,bot,_=ctx['AB'];bottom[j['id']]=bot
     for t,x in diff.items():
      a,b,c,d=x.s['AB'];con[t]=dict(metrics=x.report(ctx,k,True),AB_IR_interval=p.ci(a,b,L,Z,F(Z-bot,Z)),AB_Overlap_interval=p.ci(c,d,L,k,F(min(k,n-k),k)))
     results.append(dict(job=j,arms=arms,contrasts=con,large_edges={'25':3,'50':2,'100':1},internal_outputs=3*L,triples=L,worlds_generated=0,elapsed_s=0,public_release_authorized=False))
    return dict(plan_sha256=PLAN,tables_sha256=TABLES,results=results,ab_bottom_sums=bottom)
