"""Load the frozen public integer parameters used in the evaluation.
No graph, propagation reference, or experimental outputs are embedded here.
"""
import json, math
from pathlib import Path
from functools import lru_cache
from fractions import Fraction as F
from generate_tables import config, lepow
from finite_bridge import load
import finite_selectors as fs
ROOT=Path(__file__).resolve().parent

def need(ok,msg):
    if not ok: raise ValueError(msg)

def key(n,K,B0,eps,split=50):return ':'.join(map(str,(n,K,B0,F(eps),split)))

@lru_cache(None)
def bank():
    x=json.loads((ROOT/'public_parameters.json').read_text());need(len(x)==90,'profile count');return x

def check(q):
    c=q['config']; n,K,B0,eps,split=(c[k] for k in ('n','K','B0','eps','split'));eps=F(eps)
    need(0<K<n and 2<=split<B0<=n,'domain');pm=load()[0];z=config(n,K,B0,eps,pm)
    need(all(c[k]==z[k] for k in ('B','T','s','den','l','Rq','Rstar')),'public schedule')
    R,star=F(c['Rq']),F(c['Rstar']);N=math.comb(n,K);g=F(1,4096)
    d=F(n,1<<(c['T']//178))+F(n*(c['T']+1)+2*K*n,1<<c['B']);u=F((1<<(c['l']+1))//N,1<<(c['l']+1))
    need((1-g)*(1+R)*d<=g*(star-1)*u,'repair')
    sm={int(k):v for k,v in q['small'].items()};lg={int(k):v for k,v in q['large'].items()}
    need(set(sm)==set(range(2,split+1)) and set(lg)==set(range(split+1,B0+1)),'coverage')
    for k,m in sm.items():need(type(m) is int and m>=0 and lepow(k*m,R),'small capacity')
    for k,(a,b) in lg.items():
        need(len(a)==len(b)==min(k,K)+1 and a[0]==b[0]==0 and a[-1]==b[-1] and lepow(a[-1],1+R),'large capacity')
        for x in (a,b):
            inc=[v-u for u,v in zip(x,x[1:])];need(all(type(t) is int for t in x) and inc[-1]>=0 and all(u>=v>=0 for u,v in zip(inc,inc[1:])),'concavity')
    return sm,lg

def prepare(n,K,B0,eps,edges,split=50):
    k=key(n,K,B0,eps,split);need(k in bank(),'no frozen public table for this profile');q=bank()[k];s,l=check(q);c=q['config']
    return fs.prepare_occ(fs.up.Config(k,n,K,B0,c['B'],c['T'],c['s'],c['den'],c['l'],split=split),s,l,edges)

if __name__=='__main__':
    for k,q in bank().items():
        c=q['config'];need(k==key(c['n'],c['K'],c['B0'],c['eps'],c['split']),'profile identity');check(q)
    print(json.dumps({'validated_public_profiles':len(bank()),'real_graphs':0,'production_draws':0}))
