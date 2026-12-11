import bisect
from functools import lru_cache

def require(ok,msg):
    if not ok: raise ValueError(msg)


@lru_cache(None)
def first_hit(m):
    # P(first hit at j)=(497/500)^j*3/500; last bin is no hit.
    require(0 < m <= 511,'gap domain')
    total=500**m
    c=tuple(total-(497**(j+1))*(500**(m-j-1)) for j in range(m))
    return total,c


def hits(m,rng):
    at=0
    while at<m:
        total,c=first_hit(m-at)
        j=bisect.bisect_right(c,rng.randrange(total))
        if j==m-at: break
        at+=j
        yield at
        at+=1


def incidence(n,E):
    inc=[[] for _ in range(n)]
    for j,e in enumerate(E):
        require(2<=len(e)<=512 and tuple(sorted(set(e)))==e and 0<=e[0]<e[-1]<n,'canonical edge')
        for v in e: inc[v].append(j)
    return inc


def contacts(n,E,inc,rng,keep_schedule=False):
    rows=[]; schedules=[] if keep_schedule else None
    for v,ids in enumerate(inc):
        dst=set(); ages=[]
        if ids:
            while rng.randrange(10)!=0: # recovery occurs before contacts
                e=E[ids[rng.randrange(len(ids))]]
                p=bisect.bisect_left(e,v)
                require(p<len(e) and e[p]==v,'incidence')
                found=tuple(e[j+(j>=p)] for j in hits(len(e)-1,rng))
                dst.update(found)
                if keep_schedule: ages.append(found)
        rows.append(tuple(sorted(dst)))
        if keep_schedule: schedules.append(ages)
    return rows,schedules


def scc_counts(rows):
    n=len(rows);rev=[[] for _ in rows]
    for u,vs in enumerate(rows):
        for v in vs:rev[v].append(u)
    # Iterative Kosaraju. SCC ids in topological order.
    seen=bytearray(n);order=[]
    for u in range(n):
        if seen[u]:continue
        seen[u]=1;stack=[(u,iter(rows[u]))]
        while stack:
            v,it=stack[-1]
            w=next(it,None)
            if w is None:order.append(v);stack.pop()
            elif not seen[w]:seen[w]=1;stack.append((w,iter(rows[w])))
    comp=[-1]*n;bits=[]
    for u in reversed(order):
        if comp[u]>=0:continue
        c=len(bits);comp[u]=c;stack=[u];mask=0
        while stack:
            v=stack.pop();mask|=1<<v
            for w in rev[v]:
                if comp[w]<0:comp[w]=c;stack.append(w)
        bits.append(mask)
    dag=[set() for _ in bits]
    for u,vs in enumerate(rows):
        c=comp[u]
        for v in vs:
            q=comp[v]
            if c!=q:
                require(c<q,'topological order')
                dag[c].add(q)
    for c in range(len(bits)-1,-1,-1):
        for q in dag[c]:bits[c]|=bits[q]
    sizes=[x.bit_count() for x in bits]
    return [sizes[c] for c in comp]


def bfs_counts(rows):
    out=[]
    for v in range(len(rows)):
        seen={v};stack=[v]
        while stack:
            for w in rows[stack.pop()]:
                if w not in seen:seen.add(w);stack.append(w)
        out.append(len(seen))
    return out


def temporal_count(schedules,s):
    # Independent event-driven execution of stored infection-age contact attempts.
    ever={s};active={s:0}
    while active:
        nxt={};new=set()
        for u,a in active.items():
            if a<len(schedules[u]):
                new.update(v for v in schedules[u][a] if v not in ever)
                nxt[u]=a+1
        ever.update(new);nxt.update((v,0) for v in new);active=nxt
    return len(ever)

