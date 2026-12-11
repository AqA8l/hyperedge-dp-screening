"""Original independent finite sampler, extracted without archive loaders."""
from upstream_sampler import Kernel, require, unrank

def original_sample(c,small,large,edges,mode,word,kernel=None):
 require(mode in (0,1),'mode'); require(c.n>=c.K>0,'K')
 edges=[tuple(e) for e in edges]
 require(all(2<=len(e)<=c.B0 and tuple(sorted(set(e)))==e and all(type(v) is int and 0<=v<c.n for v in e) for e in edges),'edge')
 require(len(set(edges))==len(edges),'duplicate edge'); edges.sort()
 def bits(b):
  v=word(b);require(type(v) is int and 0<=v<1<<b,'word range');return v
 if bits(c.branch_bits)==0:return unrank(c.n,c.K,bits(c.l+1)%c.N)
 ke=Kernel(c.B) if kernel is None else kernel; require(ke.B==c.B,'kernel width')
 lg=[e for e in edges if len(e)>c.split];ret=[e for e in lg if bits(c.s)>=c.den]
 scores=[0]*c.n
 for e in edges:
  if len(e)<=c.split:
   for v in e:scores[v]-=small[len(e)]
 for v in range(c.n):scores[v]-=ke.noise(c.T,bits(c.B))
 inc=[[] for _ in range(c.n)];hits=[0]*len(ret);ds=[]
 for i,e in enumerate(ret):
  j=large[len(e)][mode];d=[y-x for x,y in zip(j,j[1:])]+[0];ds.append(d)
  for v in e: scores[v]+=d[0];inc[v].append(i)
 active=list(range(c.n));out=[]
 for _ in range(c.K):
  mx=max(scores[v] for v in active);w=[ke.floor(mx-scores[v]) for v in active];total=sum(w);require(total>0,'weights')
  U=bits(c.B);cum=0
  for v,x in zip(active,w):
   cum+=x
   if ke.M*cum//total>U:break
  else:raise ValueError('cdf')
  active.remove(v);out.append(v)
  for i in inc[v]:
   h=hits[i];hits[i]+=1;change=ds[i][h+1]-ds[i][h]
   for x in ret[i]:
    if x in active:scores[x]+=change
 return tuple(sorted(out))
