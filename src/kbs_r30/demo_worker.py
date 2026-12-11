"""R12 internal synthetic integration only; no real data input or production RNG."""
import argparse,hashlib,json,pathlib,random,sys
inputs=pathlib.Path(__file__).resolve().parent/'inputs'
import evaluation as u
from fixture_tables import pair
import propagation as sw
import graph_stdlib as gs

def need(ok,msg):
    if not ok: raise ValueError(msg)
def seed(*parts):return int.from_bytes(hashlib.sha256(('KBS_R12_SYNTHETIC|'+ '|'.join(map(str,parts))).encode()).digest(),'big')
def run():
    results=[];checks=0;worlds=0;outputs=0;paired=0
    for label,B,n,expected,profile in [('Small',25,64,67,'A154'),('Mixed',55,64,68,'A162')]:
        raw=(inputs/(label+'.txt')).read_bytes();rec=gs.edge_rows(raw,'space')
        g=gs.main_graph(rec,n,B,len(rec),expected);E=g.edges;K=n//20
        need(g.ids==tuple(range(100,100+n)),'synthetic roster')
        need(len(rec)>len(E),'duplicates fixture');need(max(map(len,E))==B,'cap fixture')
        ch,mh=gs.graph_hashes(g,profile);inc=sw.incidence(n,E);y={}
        for batch in ('A','B'):
            s=[0]*n
            for i in range(300):
                rows,sched=sw.contacts(n,E,inc,random.Random(seed('SW',label,batch,i)),i<3)
                v=sw.scc_counts(rows);need(all(1<=x<=n for x in v),'range')
                if i<3:
                    need(v==sw.bfs_counts(rows)==[sw.temporal_count(sched,k) for k in range(n)],'independent propagation checks');checks+=2*n
                s=[x+t for x,t in zip(s,v)];worlds+=1
            y[batch]=s
        y['AB']=[x+z for x,z in zip(y['A'],y['B'])]
        jobs=[]
        for eps in u.EPS:
            arms=[['PM'],['HD-JOINT'],['HD-FASTJOINT']] if label=='Small' else [['OCC','MF'],['HD-JOINT'],['HD-FASTJOINT']]
            for arm in arms:
                j=dict(graph='Synthetic-'+label,n=n,K=K,B0=B,edges=len(E),epsilon=eps,methods=arm,draws_per_method=4,index=len(jobs))
                r=u.evaluate(j,E,y,random.Random(seed('SELECT',label,eps,','.join(arm))),pair)
                r.pop('setup_s');r.pop('evaluation_s')
                for m in r['metrics'].values():
                    for tag,z in m.items():
                        need(0<=z['IR']<=1 and 0<=z['Overlap']<=1,'metric range');checks+=2
                        if z['excess_IR'] is not None:
                            need(abs(z['IR']-(K*z['worlds']/z['oracle_sum']+(1-K*z['worlds']/z['oracle_sum'])*z['excess_IR']))<1e-12,'excess affine identity');checks+=1
                if r['paired_OCC_minus_MF']:
                    for tag in y:
                        for metric in ('IR','Overlap','excess_IR','additional_infections_per_seed'):
                            a,b=r['metrics']['OCC'][tag][metric],r['metrics']['MF'][tag][metric]
                            d=r['paired_OCC_minus_MF'][tag][metric]
                            need((a is None and b is None and d is None) or abs(a-b-d)<1e-12,'paired identity');checks+=1
                outputs+=r['internal_selector_outputs'];paired+=r['paired_draws'];jobs.append(r)
        results.append(dict(graph=label,n=n,B0=B,K=K,raw_records=len(rec),edges=len(E),canonical_sha256=ch,map_sha256=mh,raw_sha256=gs.sha(raw),profile=profile,reference_sha256=gs.sha(json.dumps(y,sort_keys=True,separators=(',',':')).encode()),reference_total={tag:sum(v) for tag,v in y.items()},jobs=jobs))
    return dict(status='SYNTHETIC_INTEGRATION_PASS',graphs=results,synthetic_worlds=worlds,synthetic_selector_outputs=outputs,synthetic_paired_draws=paired,checks=checks,real_graphs=0,real_worlds=0,production_draws=0,public_release_authorized=False)
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2,allow_nan=False))
