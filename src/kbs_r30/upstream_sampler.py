from dataclasses import dataclass
import math

def require(ok,msg):
 if not ok: raise ValueError(msg)


@dataclass(frozen=True)
class Config:
 id:str; n:int; K:int; B0:int; B:int; T:int; s:int; den:int; l:int; split:int=50; branch_bits:int=12
 @property
 def N(self): return math.comb(self.n,self.K)


def unrank(n,K,r):
 require(0<=K<=n and 0<=r<math.comb(n,K),'rank')
 out=[];start=0
 for left in range(K,0,-1):
  for v in range(start,n-left+1):
   count=math.comb(n-v-1,left-1)
   if r<count:out.append(v);start=v+1;break
   r-=count
 require(r==0 and len(out)==K,'unrank invariant')
 return tuple(out)


def exact(B,d):return (1<<(B+8*d))//pow(257,d)


class Kernel:
 def __init__(self,B):
  self.B=B;self.M=1<<B;self.S=1<<(B+32);S=self.S;a=S*256//257;b=(S*256+256)//257;self.powers=[(a,b)]
  for _ in range((178*B).bit_length()):
   a,b=a*a//S,(b*b+S-1)//S;self.powers.append((a,b))
  self.cache={0:self.M};self.noise_cache={}
 def floor(self,d):
  require(d>=0,'negative exponent')
  if d>=178*self.B:return 0
  if d in self.cache:return self.cache[d]
  S=self.S;lo=hi=S;j=d;i=0
  while j:
   if j&1:
    a,b=self.powers[i];lo=lo*a//S;hi=(hi*b+S-1)//S
   j>>=1;i+=1
  l=lo>>32;u=hi>>32
  if l!=u:l=exact(self.B,d)
  self.cache[d]=l;return l
 def noise(self,T,U):
  # Cache only within a single sampler kernel; public toy tests can reuse it.
  key=(T,U)
  if key in self.noise_cache:return self.noise_cache[key]
  lo,hi=0,T
  while lo<hi:
   mid=(lo+hi)//2;th=self.M-self.floor(mid+1)-1
   if U<th:hi=mid
   else:lo=mid+1
  self.noise_cache[key]=lo;return lo

