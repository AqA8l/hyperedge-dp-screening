"""Run C17 tests in isolated child interpreters with assertions."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root=Path(__file__).resolve().parents[1]
targets=("tests/r10_original.py","tests/c17_adapters.py","tests/c17_hdf.py",
         "tests/c17_cutoff_bank.py","src/c17/r11_public_fixture.py","tests/r19_arithmetic.py",
         "tests/c17_secondary.py")
if not __debug__:
    raise SystemExit("Assertions are required")
env=dict(os.environ,PYTHONIOENCODING="utf-8",
         PYTHONPATH=os.pathsep.join(str(root/p) for p in ("src/c17","src/kbs_r30")))
failed=False
for name in targets:
    start=time.monotonic()
    process=subprocess.run([sys.executable,"-B",str(root/name)],cwd=root,env=env,
                           capture_output=True,encoding="utf-8",timeout=300)
    print(json.dumps(dict(test=name,seconds=round(time.monotonic()-start,3),
                          exit=process.returncode,stdout=process.stdout,stderr=process.stderr)),flush=True)
    failed |= process.returncode != 0
sys.exit(int(failed))
