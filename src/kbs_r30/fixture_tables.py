import evaluation as u
from generate_tables import config,tables,validate
fs=u.fs

def pair(n,K,B,e,E):
    c=config(n,K,B,e,fs.load()[0]);c['id']='public';s,l=tables(c,65);validate(c,s,l)
    return fs.prepare_occ(fs.up.Config(c['id'],n,K,B,c['B'],c['T'],c['s'],c['den'],c['l']),{int(k):v for k,v in s.items()},{int(k):v for k,v in l.items()},E)

