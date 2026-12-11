"""Read-only aggregate arithmetic audit, NOT an execution or authorization gate.
Input adapter: one JSON object with plan_sha256, tables_sha256, results (20 exact
outputs of paired_cutoff_core.evaluate), ab_bottom_sums (job id -> independently
bound integer bottom-K AB sum). No node IDs, vectors, random words or raw sets.
External execution/reference provenance must be separately verified.
"""
import argparse, hashlib, json, math
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from cutoff_tables import GRAPHS
PLAN='59425d5e2730325acc801f5b6b4b2945f1ef145f1c50b9bf3fa8d10f6edb030f'
TABLES='646fae019a4438a1b45af066255ef99d7c677758e4c6b00ad47edeca470c4222'
L=1024; CUTS=('25','50','100'); TAGS=('A','B','AB')
FIELDS=('samples','score_sum','score_square_sum','overlap_count_sum','overlap_count_square_sum','oracle_sum','worlds','IR','IR_selector_SE','Overlap','Overlap_selector_SE','excess_IR','excess_IR_selector_SE','additional_infections_per_seed','additional_infections_selector_SE')
def need(x,msg):
    if not x: raise ValueError(msg)
def integer(v): return type(v) is int
def keys(x,s): return isinstance(x,dict) and set(x)==set(s)
def close(a,b):
    if b is None: return a is None
    return type(a) in (float,int) and math.isfinite(a) and math.isclose(a,float(b),rel_tol=2e-11,abs_tol=2e-12)
def registered_plan():
    return [dict(id=f"{name}_K{k}_e{eps}", graph=name,n=n,B0=cap,edges=m,K=k,
                 epsilon=str(eps),cutoffs=[25,50,100],triples=L)
            for name,n,cap,m in GRAPHS for k in (n//20,n//10) for eps in (1,4)]

def load_plan():
    b=(json.dumps(registered_plan(),sort_keys=True,indent=2)+'\n').encode();need(hashlib.sha256(b).hexdigest()==PLAN,'plan bytes');p=json.loads(b);need(len(p)==20 and len({j['id'] for j in p})==20,'plan coverage');return p
def root(x):
    need(x>=0,'negative variance');scale=10**12;a,b=x.numerator*scale**2,x.denominator;q=math.isqrt(a//b);return F(q+(q*q*b<a),scale)
def moment(s,q,lo,hi):
    need(integer(s) and integer(q) and L*lo<=s<=L*hi and q>=0 and (q-s)%2==0,'moment integer/support/parity')
    need(L*q>=s*s and q<=(lo+hi)*s-L*lo*hi,'moment variance/support')
    return F(L*q-s*s,L*(L-1))
def interval(s,q,den,d):
    mu=F(s,L*den);v=F(L*q-s*s,L*(L-1)*den**2);rad=root(18*v/L)+42*d/(L-1)
    return mu,root(v/L),max(-d,mu-rad),min(d,mu+rad)
def check_report(report,j,contrast,oracle,bot):
    need(keys(report,TAGS),'views');k,n=j['K'],j['n'];h=max(0,2*k-n);d=k-h
    for tag in TAGS:
        r=report[tag];need(keys(r,FIELDS),'report fields');m=600 if tag=='AB' else 300;z=oracle[tag]
        need(all(integer(r[f]) for f in FIELDS[:7]) and (r['samples'],r['worlds'],r['oracle_sum'])==(L,m,z),'counts/oracle')
        need(m*k<=z<=m*k*n,'oracle bounds')
        a,b,c,e=(r[f] for f in FIELDS[1:5]);low=bot if tag=='AB' else m*k
        v=moment(a,b,-(z-low) if contrast else low,z-low if contrast else z)
        w=moment(c,e,-d if contrast else h,d if contrast else k)
        off=0 if contrast else m*k
        mean=F(a,L);se=math.sqrt(float(v/L));ovse=math.sqrt(float(w/L))
        expected={'IR':mean/z,'IR_selector_SE':se/z,'Overlap':F(c,L*k),'Overlap_selector_SE':ovse/k,'excess_IR':(mean-off)/(z-m*k) if z>m*k else None,'excess_IR_selector_SE':se/(z-m*k) if z>m*k else None,'additional_infections_per_seed':(mean-off)/(m*k),'additional_infections_selector_SE':se/(m*k)}
        for f,x in expected.items():need(close(r[f],x),'metric '+f)
    need(report['A']['score_sum']+report['B']['score_sum']==report['AB']['score_sum'],'AB pooled score')
    # Sum of products inferred from the squares of A+B must satisfy Cauchy.
    qa,qb,qab=(report[t]['score_square_sum'] for t in TAGS);cross=qab-qa-qb
    need(cross%2==0 and cross*cross<=4*qa*qb,'AB square compatibility')
def audit(payload):
    need(keys(payload,('plan_sha256','tables_sha256','results','ab_bottom_sums')),'adapter fields')
    need(payload['plan_sha256']==PLAN and payload['tables_sha256']==TABLES,'declared plan/tables hashes')
    plan=load_plan();jobs={j['id']:j for j in plan};rs=payload['results'];bottom=payload['ab_bottom_sums'];need(isinstance(rs,list) and len(rs)==20 and keys(bottom,jobs),'20 jobs and bottom sums')
    seen=set();out=[];group=[]
    for r in rs:
        need(keys(r,('job','arms','contrasts','large_edges','internal_outputs','triples','worlds_generated','elapsed_s','public_release_authorized')),'result fields')
        j=r['job'];i=j['id'];need(i in jobs and j==jobs[i] and i not in seen,'unique exact job');seen.add(i);k,n=j['K'],j['n']
        need(r['triples']==L and r['internal_outputs']==3*L and r['worlds_generated']==0 and r['public_release_authorized'] is False,'run scope');need(type(r['elapsed_s']) in (float,int) and math.isfinite(r['elapsed_s']) and r['elapsed_s']>=0,'elapsed')
        a,c,e=r['arms'],r['contrasts'],r['large_edges'];need(keys(a,CUTS) and keys(c,('25','100')) and keys(e,CUTS),'three arms/two contrasts');need(all(integer(e[t]) for t in CUTS) and 0<=e['100']<=e['50']<=e['25']<=j['edges'],'edge role counts')
        oracle={t:a['50'][t]['oracle_sum'] for t in TAGS};bot=bottom[i];need(integer(bot) and 600*k<=bot<=oracle['AB']<=oracle['A']+oracle['B'],'AB bottom/oracle')
        for t in CUTS:
            check_report(a[t],j,False,oracle,bot)
            group.append({'graph':j['graph'],'job':i,'cutoff':int(t),'IR':F(a[t]['AB']['score_sum'],L*oracle['AB']),'Overlap':F(a[t]['AB']['overlap_count_sum'],L*k)})
        for t in ('25','100'):
            x=c[t];need(keys(x,('metrics','AB_IR_interval','AB_Overlap_interval')),'contrast fields');check_report(x['metrics'],j,True,oracle,bot)
            for tag in TAGS:
                for sf,qf in [('score_sum','score_square_sum'),('overlap_count_sum','overlap_count_square_sum')]:
                    dr=x['metrics'][tag];p=a[t][tag];q=a['50'][tag];need(dr[sf]==p[sf]-q[sf],'paired mean identity');cross=p[qf]+q[qf]-dr[qf];need(cross%2==0 and cross*cross<=4*p[qf]*q[qf],'paired square compatibility')
            b=x['metrics']['AB']
            for metric,sf,qf,den,d in [('IR','score_sum','score_square_sum',oracle['AB'],F(oracle['AB']-bot,oracle['AB'])),('Overlap','overlap_count_sum','overlap_count_square_sum',k,F(min(k,n-k),k))]:
                m,se,lo,hi=interval(b[sf],b[qf],den,d);v=x['AB_'+metric+'_interval'];need(keys(v,('mean','se','lower_fraction','upper_fraction','lower','upper')),'CI fields')
                need(F(v['lower_fraction'])==lo and F(v['upper_fraction'])==hi and all(close(v[f],y) for f,y in [('mean',m),('se',se),('lower',lo),('upper',hi)]),'exact CI mismatch')
                out.append({'job':i,'graph':j['graph'],'cutoff':int(t),'metric':metric,'mean':str(m),'lower':str(lo),'upper':str(hi),'direction':'positive' if lo>0 else 'negative' if hi<0 else 'inconclusive'})
    need(seen==set(jobs) and len(out)==80,'coverage')
    counts={m:dict(Counter(x['direction'] for x in out if x['metric']==m)) for m in ('IR','Overlap')}
    means=[]
    for g in sorted({j['graph'] for j in plan}):
        for t in (25,50,100):
            rows=[x for x in group if x['graph']==g and x['cutoff']==t];need(len(rows)==4,'graph group')
            means.append(dict(graph=g,cutoff=t,IR=str(sum(x['IR'] for x in rows)/4),Overlap=str(sum(x['Overlap'] for x in rows)/4)))
    return dict(status='ARITHMETIC_PASS_NOT_EXECUTION_CERTIFICATION',jobs=20,triples=20*L,internal_outputs=60*L,paired_contrast_observations=40*L,intervals=out,directions=counts,graph_means=means,provenance_verified=False,release_authorized=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args();print(json.dumps(audit(json.loads(a.input.read_bytes())),sort_keys=True,indent=2))
