"""Replay the R30 fixture with explicit LF output on every platform."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

snapshot = Path(__file__).resolve().parents[1] / "src/kbs_r30"
sys.path.insert(0, str(snapshot))
import mpmath
from run_checks import verify


def main():
    assert __debug__ and mpmath.__version__ == "1.3.0"
    files = verify(snapshot)
    worker = "import runpy,sys; sys.stdout.reconfigure(newline=chr(10)); runpy.run_path(sys.argv[1], run_name='__main__')"
    result = subprocess.run(
        [sys.executable, "-B", "-c", worker, str(snapshot / "demo_worker.py")],
        cwd=snapshot, check=True, capture_output=True, timeout=240,
    )
    assert not result.stderr
    assert result.stdout == (snapshot / "EXPECTED_synthetic.json").read_bytes()
    payload = json.loads(result.stdout)
    assert payload["checks"] == 1911
    assert payload["real_graphs"] == payload["real_worlds"] == payload["production_draws"] == 0
    assert verify(snapshot) == files
    keys = ("checks", "synthetic_worlds", "synthetic_selector_outputs",
            "synthetic_paired_draws", "real_graphs", "real_worlds", "production_draws")
    print(json.dumps({**{k: payload[k] for k in keys}, "manifest_files": files,
                      "expected_sha256": hashlib.sha256(result.stdout).hexdigest(),
                      "status": "PASS", "python": sys.version.split()[0]}))


if __name__ == "__main__":
    main()
