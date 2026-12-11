import json
import random
from upstream_sampler import Config
from ct_reference import coefficients, pair
from fresh_world_arithmetic import analyze


c=Config("artificial",6,2,4,12,12,6,32,4,split=2)
small={2:2}
large={k:((0,2,3),(0,2,3)) for k in (3,4)}
edges=((0,1),(0,1,2),(1,3,5))
a,j=coefficients(c,small)
assert a=={2:2} and j>0
for coin in (0,1,2):
    rng=random.Random(coin)
    roles=set()
    def word(role,index,width):
        key=(role,index)
        assert key not in roles
        roles.add(key)
        return coin if role=="branch" else rng.getrandbits(width)
    occ,ct=pair(c,small,large,a,edges,word)
    assert all(len(s)==2 and tuple(sorted(set(s)))==s for s in (occ,ct))
    assert (occ==ct and roles=={("branch",0),("rank",0)}) if coin==0 else ("small",0) in roles
D=[(1,-1,0,0)]*256
X=[(3,2,1,1)]*256
pos=analyze(D,X,4,1)
neg=analyze([(-1,1,0,0)]*256,X,4,1)
assert pos["center"]==1 and neg["center"]==-1
assert pos["low"]==-neg["high"] and pos["high"]==-neg["low"]
try:
    analyze(D[:-1],X,4,1)
except ValueError:
    pass
else:
    raise AssertionError("wrong stage accepted")
print(json.dumps({"status":"PASS","CT_artificial_role_tapes":3,
                  "A161_arithmetic_cases":3,"real_graphs":0,"real_draws":0}))
