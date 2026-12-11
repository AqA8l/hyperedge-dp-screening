from dataclasses import dataclass
import upstream_sampler as up

@dataclass(frozen=True)
class Prepared:
 c:object; large:tuple; bg:tuple; increments:tuple


def prepare(c,S,L,edges):
 up.require(c.n>=c.K>0,'K'); E=[tuple(e) for e in edges]
 up.require(all(2<=len(e)<=c.B0 and tuple(sorted(set(e)))==e and all(type(v) is int and 0<=v<c.n for v in e) for e in E),'edge')
 up.require(len(set(E))==len(E),'duplicate edge'); E.sort();bg=[0]*c.n
 for e in E:
  if len(e)<=c.split:
   for v in e:bg[v]-=S[len(e)]
 ds=tuple(tuple(tuple(y-x for x,y in zip(j,j[1:]))+(0,) for j in L[k]) if k>c.split else () for k in range(c.B0+1))
 return Prepared(c,tuple(e for e in E if len(e)>c.split),tuple(bg),ds)


def pair(p,word):
 c=p.c
 def bits(b):
  v=word(b);up.require(type(v) is int and 0<=v<1<<b,'word range');return v
 if bits(c.branch_bits)==0:
  t=up.unrank(c.n,c.K,bits(c.l+1)%c.N);return t,t
 ke=up.Kernel(c.B);ret=[e for e in p.large if bits(c.s)>=c.den]
 base=[v-ke.noise(c.T,bits(c.B)) for v in p.bg];inc=[[] for _ in range(c.n)]
 for i,e in enumerate(ret):
  for v in e:inc[v].append(i)
 us=[bits(c.B) for _ in range(c.K)]
 def arm(mode):
  scores=base.copy();hits=[0]*len(ret);ds=[p.increments[len(e)][mode] for e in ret]
  for e,d in zip(ret,ds):
   for v in e:scores[v]+=d[0]
  active=list(range(c.n));alive=bytearray(b'\x01')*c.n;out=[]
  for U in us:
   mx=max(scores[v] for v in active);w=[ke.floor(mx-scores[v]) for v in active];total=sum(w);up.require(total>0,'weights');cum=0
   for v,x in zip(active,w):
    cum+=x
    if ke.M*cum//total>U:break
   else:raise ValueError('cdf')
   active.remove(v);alive[v]=0;out.append(v)
   for i in inc[v]:
    h=hits[i];hits[i]+=1;change=ds[i][h+1]-ds[i][h]
    for x in ret[i]:
     if alive[x]:scores[x]+=change
  return tuple(sorted(out))
 return arm(0),arm(1)

