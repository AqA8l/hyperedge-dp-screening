import finite_selectors as fs

def draw_occ_fast(p,word,mode=1):
    """Same retention, noise, exact weights, order, and CDF as original."""
    c=p.c;fs.require(mode in (0,1),'arm')
    if word(c.branch_bits)==0:return fs.up.unrank(c.n,c.K,word(c.l+1)%c.N)
    ke=fs.up.Kernel(c.B);ret=[e for e in p.large if word(c.s)>=c.den]
    scores=[v-ke.noise(c.T,word(c.B)) for v in p.bg];inc=[[] for _ in range(c.n)]
    for i,e in enumerate(ret):
        for v in e:inc[v].append(i)
    us=[word(c.B) for _ in range(c.K)];hits=[0]*len(ret);ds=[p.increments[len(e)][mode] for e in ret]
    for e,d in zip(ret,ds):
        for v in e:scores[v]+=d[0]
    active=list(range(c.n));alive=bytearray(b'\x01')*c.n;out=[]
    for U in us:
        mx=max(scores[v] for v in active);w=[ke.floor(mx-scores[v]) for v in active];total=sum(w);fs.require(total>0,'weights')
        target=((U+1)*total+ke.M-1)>>c.B;cum=0
        for v,x in zip(active,w):
            cum+=x
            if cum>=target:break
        else:raise ValueError('CDF')
        active.remove(v);alive[v]=0;out.append(v)
        for i in inc[v]:
            h=hits[i];hits[i]+=1;change=ds[i][h+1]-ds[i][h]
            if change:
                for x in ret[i]:
                    if alive[x]:scores[x]+=change
    return fs.check_set(tuple(sorted(out)),c.n,c.K)

