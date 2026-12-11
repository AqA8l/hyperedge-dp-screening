"""A203/A209 v1 structural scores on caller-supplied canonical hypergraphs."""
from collections import Counter, defaultdict, deque
import itertools
import math

def bfs_dist(n,E,s):
    # shortest edge path from ANY incident edge, then add one
    adj=[[j for j,f in enumerate(E) if i!=j and len(e&f)>=s] for i,e in enumerate(E)]
    inc=[[i for i,e in enumerate(E) if v in e] for v in range(n)]
    rows=[]
    for v in range(n):
        d={i:0 for i in inc[v]}; q=deque(inc[v])
        while q:
            i=q.popleft()
            for j in adj[i]:
                if j not in d: d[j]=d[i]+1;q.append(j)
        rows.append([0 if v==u else min((d[i]+1 for i in inc[u] if i in d),default=math.inf) for u in range(n)])
    return rows

def floyd_dist(n,E,s):
    m=len(E); d=[[0 if i==j else 1 if len(e&f)>=s else math.inf for j,f in enumerate(E)] for i,e in enumerate(E)]
    for k in range(m):
        for i in range(m):
            for j in range(m):d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    return [[0 if v==u else min((d[i][j]+1 for i,e in enumerate(E) if v in e for j,f in enumerate(E) if u in f),default=math.inf) for u in range(n)] for v in range(n)]

def score(row,L):
    counts=Counter(int(d) for d in row if 0<d<=L)
    if not counts:return 0.0
    masses={h:c*math.exp(-(h/L)**2) for h,c in counts.items()}; total=math.fsum(masses.values())
    ps={h:x/(math.e*total) for h,x in masses.items()}
    assert abs(math.fsum(ps.values())-1/math.e)<1e-14
    return math.fsum(-p*math.log(p)/h**2 for h,p in ps.items())

def both(rows,r):
    zs=[max((d for d in row if math.isfinite(d)),default=0) for row in rows]
    L=(sum(zs)+len(zs)*r-1)//(len(zs)*r)
    h=[score(row,(z+r-1)//r) for row,z in zip(rows,zs)]
    e=[score(row,L) for row in rows]
    return math.fsum(h)/len(rows),math.fsum(e)/len(rows)

def bits(mask):
 while mask:
  z=mask&-mask;yield z.bit_length()-1;mask^=z

def node_dist(n,E):
 # s=1 projected node adjacency is exact for min-incident-edge distance.
 A=[0]*n
 for e in E:
  m=sum(1<<v for v in e)
  for v in e:A[v]|=m
 out=[];full=(1<<n)-1
 for v in range(n):
  row=[math.inf]*n;row[v]=0;front=seen=1<<v;h=0
  while front and seen!=full:
   nxt=0
   for u in bits(front):nxt|=A[u]
   front=nxt&~seen;seen|=front;h+=1
   for u in bits(front):row[u]=h
  out.append(row)
 return out

def build_two(n,E):
 # Each unordered node pair is a bucket; edges adjacent iff share any bucket.
 pair=defaultdict(int);inc=[0]*n;members=[]
 for i,e in enumerate(E):
  bit=1<<i;members.append(sum(1<<v for v in e))
  for v in e:inc[v]|=bit
  for key in itertools.combinations(e,2):pair[key]|=bit
 adj=[]
 for e in E:
  mask=0
  for key in itertools.combinations(e,2):mask|=pair[key]
  adj.append(mask)
 return inc,members,adj,len(pair)

def edge_dist(n,inc,members,adj):
 out=[];full=(1<<n)-1
 for v in range(n):
  row=[math.inf]*n;row[v]=0;front=seen=inc[v];seen_nodes=1<<v;h=1
  while front and seen_nodes!=full:
   new_nodes=0
   for i in bits(front):new_nodes|=members[i]
   new_nodes&=~seen_nodes;seen_nodes|=new_nodes
   for u in bits(new_nodes):row[u]=h
   if seen_nodes==full:break
   nxt=0
   for i in bits(front):nxt|=adj[i]
   front=nxt&~seen;seen|=front;h+=1
  out.append(row)
 return out

def scores(n, edges):
    """Fixed s=1,2 and r=1; retain the original v1 average."""
    edges = tuple(tuple(e) for e in edges)
    if type(n) is not int or n <= 0 or len(set(edges)) != len(edges) or any(
        tuple(sorted(set(e))) != e or len(e) < 2 or
        any(type(v) is not int or not 0 <= v < n for v in e)
        for e in edges
    ):
        raise ValueError("canonical graph required")
    d1 = node_dist(n, edges)
    inc, members, adjacent, _ = build_two(n, edges)
    d2 = edge_dist(n, inc, members, adjacent)
    return tuple(both([d1[v], d2[v]], 1) for v in range(n))
