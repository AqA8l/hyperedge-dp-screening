"""Public artificial full-count evaluator; never accesses a real graph."""
from paired_cutoff_core import *
import random
n,K,B0=103,1,102
E=tuple(sorted({tuple(range(k)) for k in (2,25,26,50,51,100,101,102)}))
pm,_,_=fs.load();cfg=gt.config(n,K,B0,F(1),pm)
table={}
for tau in CUTS:
    s,j=make_tables(cfg,tau,65);table[str(tau)]=dict(config=dict(cfg,id='public',split=tau),small=s,large=j)
y={'A':[300+v for v in range(n)],'B':[300+2*(n-v) for v in range(n)]}
y['AB']=[a+b for a,b in zip(y['A'],y['B'])]
job=dict(id='public',graph='artificial',n=n,K=K,B0=B0,edges=len(E),epsilon='1',cutoffs=list(CUTS),triples=L)
r=evaluate(job,table,E,y,random.Random(1701))
count=0
for t in (25,100):
    for k in y:
        for metric in ('IR','Overlap','excess_IR','additional_infections_per_seed'):
            assert abs(r['arms'][t][k][metric]-r['arms'][50][k][metric]-r['contrasts'][t]['metrics'][k][metric])<1e-12
            count+=1
    for met in ('IR','Overlap'):
        a=r['contrasts'][t]['AB_'+met+'_interval'];assert F(a['lower_fraction'])<=F(a['upper_fraction'])
        count+=1
assert r['internal_outputs']==3072 and r['triples']==1024
print(json.dumps(dict(public_triples=r['triples'],public_outputs=r['internal_outputs'],checks=count,real_draws=0)))
