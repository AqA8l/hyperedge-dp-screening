#!/usr/bin/env python3
"""Run only the bundled artificial fixture; no real-data or production entrypoint."""
import hashlib, json, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parent

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def manifest(raw):
    out={}
    for line in raw.decode().splitlines():
        h,k=line.split('  ',1);p=pathlib.PurePosixPath(k)
        need(k and p.as_posix()==k and not p.is_absolute() and '..' not in p.parts and '\\' not in k and ':' not in k and k not in out,'manifest path')
        need(len(h)==64 and all(c in '0123456789abcdef' for c in h),'manifest hash')
        out[k]=h
    return out

def verify(root):
    m=manifest((root/'MANIFEST.sha256').read_bytes());actual=set()
    for p in root.rglob('*'):
        if p.relative_to(root).parts[0] == '.git': continue
        need(not p.is_symlink(),'symlink')
        if p.is_file() and p!=root/'MANIFEST.sha256':actual.add(p.relative_to(root).as_posix())
    need(actual==set(m),'inventory')
    for k,h in m.items():need(sha((root/k).read_bytes())==h,'hash '+k)
    return len(m)

def main():
    need(len(sys.argv)==1 and __debug__,'no input arguments; assertions required')
    import mpmath
    need(mpmath.__version__=='1.3.0','mpmath version')
    n=verify(ROOT)
    result=subprocess.run([sys.executable,'-B',str(ROOT/'demo_worker.py')],cwd=ROOT,capture_output=True,timeout=240)
    need(result.returncode==0 and not result.stderr,'fixture failed: '+result.stderr.decode(errors='replace')[-2000:])
    need(result.stdout==(ROOT/'EXPECTED_synthetic.json').read_bytes(),'fixture output differs from R12')
    x=json.loads(result.stdout);need(x['real_graphs']==x['real_worlds']==x['production_draws']==0,'scope')
    need(verify(ROOT)==n,'post-run manifest')
    print(json.dumps(dict(status='R13_SYNTHETIC_SOURCE_MINIMIZATION_PASS',python=sys.version.split()[0],mpmath=mpmath.__version__,manifest=n,expected_sha256=sha(result.stdout),synthetic_graphs=len(x['graphs']),synthetic_worlds=x['synthetic_worlds'],synthetic_selector_outputs=x['synthetic_selector_outputs'],checks=x['checks'],real_graphs=0,real_worlds=0,production_draws=0,public_release_authorized=False),indent=2))
if __name__=='__main__':main()
