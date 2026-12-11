"""Check aggregate-only CLI results and rejected inputs with an artificial cycle."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

tool=Path(__file__).resolve().parents[1]/"scripts/evaluate_structural.py"
assert __debug__
with tempfile.TemporaryDirectory() as temp:
    d=Path(temp).resolve()
    g=d/"graph.txt"
    r=d/"reference.json"
    g.write_text("0 1\n0 3\n1 2\n2 3\n",encoding="ascii")
    fixture={"A":[300,301,302,303],"B":[303,302,301,300],"AB":[603]*4}
    r.write_text(json.dumps(fixture),encoding="utf-8")
    args=[sys.executable,"-B",str(tool),"--graph",str(g),"--reference",str(r),
          "--n","4","--k","2","--cap","2"]
    result=json.loads(subprocess.check_output(args))
    expected={
        "A":{"IR":601/605,"Overlap":0,"excess_IR":1/5,"additional_infections_per_seed":1/600},
        "B":{"IR":1,"Overlap":1,"excess_IR":1,"additional_infections_per_seed":5/600},
        "AB":{"IR":1,"Overlap":1,"excess_IR":1,"additional_infections_per_seed":6/1200},
    }
    assert result["metrics"]=={"HDF":expected,"EHDF":expected}
    assert set(result)=={"scope","metrics","worlds_generated","selector_draws","reference_provenance_verified"}
    assert result["worlds_generated"]==result["selector_draws"]==0
    for view in ([604]*4,[603]*3,["bad",603,603,603]):
        r.write_text(json.dumps(dict(fixture,AB=view)),encoding="utf-8")
        failed=subprocess.run(args,capture_output=True)
        assert failed.returncode==1 and not failed.stdout and b"BLOCKED" in failed.stderr
print(json.dumps({"status":"PASS","artificial_graphs":1,"metric_comparisons":24,"negative_cases":3}))
