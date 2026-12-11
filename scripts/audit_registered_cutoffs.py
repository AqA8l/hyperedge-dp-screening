"""Recompute registered R11 intervals from a local authorized aggregate file."""
import argparse
import json
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/"src/c17"),str(root/"src/kbs_r30")]
from replay_r11 import audit
from verify_inputs import checked


def main():
    if not __debug__:
        raise SystemExit("Assertions are required")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aggregate",type=Path,help="absolute path to the R19 aggregate adapter")
    args=parser.parse_args()
    try:
        path=checked(args.aggregate)
        if path.resolve().is_relative_to(root) or path.stat().st_size>16*1024*1024:
            raise ValueError("invalid aggregate location or size")
        result=audit(json.loads(path.read_bytes()))
    except (OSError,ValueError,KeyError,TypeError) as error:
        print(json.dumps({"status":"BLOCKED","error_type":type(error).__name__}),file=sys.stderr)
        return 1
    print(json.dumps(result,sort_keys=True,indent=2))
    return 0


if __name__=="__main__":
    sys.exit(main())
