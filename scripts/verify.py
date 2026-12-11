"""Run the frozen R30 checks and the C16 artificial checks."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[1]
reference = root / "src" / "kbs_r30"


def run(script, args=()):
    now = time.monotonic()
    result = subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        cwd=root, capture_output=True, text=True, timeout=300, check=True,
    )
    if result.stderr:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout), round(time.monotonic() - now, 3)


def smoke():
    config = json.loads((root / "configs/synthetic_cli.json").read_text())
    for case in config["cases"]:
        method = case["method"]
        result, elapsed = run(reference / "evaluate_benchmark.py", [
            "--method", method, "--graph", reference / "inputs" / case["graph"],
            "--n", case["n"], "--k", case["k"], "--cap", case["cap"],
            "--epsilon", config["epsilon"], "--draws", config["draws"],
            "--seed", config["seed"],
        ])
        payload = result["internal_result"]
        assert result["reference_worlds"] == 600 and result["production_draws"] == 0
        draws = config["draws"]
        if method == "cutoffs":
            assert set(payload["arm_means"]) == {"25", "50", "100"}
            assert payload["triples"] == draws and payload["internal_outputs"] == 3 * draws
        else:
            expected = {"OCC", "MF"} if method == "OCC-MF" else {"PM"}
            assert set(payload["metrics"]) == expected
            assert payload["internal_selector_outputs"] == len(expected) * draws
            if method == "OCC-MF":
                assert payload["paired_draws"] == draws
        print(json.dumps({"test": method + " artificial CLI", "seconds": elapsed, "status": "PASS"}), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Verification requires assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke-only", action="store_true")
    args = parser.parse_args()
    try:
        if not args.smoke_only:
            for script in (root / "tests" / "frozen_fixture.py", reference / "public_tables.py",
                           root / "tests" / "exact_pm.py"):
                result, elapsed = run(script)
                print(json.dumps({"test": script.name, "seconds": elapsed, "result": result}), flush=True)
        smoke()
    except subprocess.CalledProcessError as error:
        print(error.stderr, file=sys.stderr)
        raise SystemExit(error.returncode)
