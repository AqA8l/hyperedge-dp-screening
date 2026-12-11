import itertools
import json
import math
import hdf


def direct_score(row,radius):
    shell = [sum(d == h for d in row)*math.exp(-(h/radius)**2)
             for h in range(1,radius+1)]
    total = sum(shell)
    return sum(-p*math.log(p)/h**2 for h,x in enumerate(shell,1)
               if x for p in (x/(math.e*total),))


universe=[e for k in (2,3) for e in itertools.combinations(range(4),k)]
checks=0
for mask in range(1<<len(universe)):
    edges=[e for i,e in enumerate(universe) if mask>>i&1]
    e=[set(row) for row in edges]
    slow=[hdf.floyd_dist(4,e,s) for s in (1,2)]
    assert slow[0]==hdf.node_dist(4,edges)
    inc,mem,adj,_=hdf.build_two(4,edges)
    assert slow[1]==hdf.edge_dist(4,inc,mem,adj)
    actual=hdf.scores(4,edges)
    for i,(a,b) in enumerate(actual):
        rows=[d[i] for d in slow]
        r=[max(d for d in row if math.isfinite(d)) for row in rows]
        avg=(sum(r)+1)//2
        want=[sum(direct_score(row,radius) for row,radius in zip(rows,radii))/2
              for radii in (r,[avg,avg])]
        assert all(abs(x-y)<1e-14 for x,y in zip((a,b),want))
        checks+=2
edges=[tuple(v-1 for v in e) for e in ((1,2,3,4),(3,4,5,6,7,8),(8,10,11),(7,9))]
assert round(hdf.scores(11,edges)[4][0],4)==0.4070
print(json.dumps({"status":"PASS","toy_graphs":1024,"distance_entries":32768,
                  "score_comparisons":checks,"real_graphs":0}))
