"""Convert one hash-pinned benchmark reference to local zero-based edge rows."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import r10_graph as graph
import KBS_new_graph_structure_audit_R2 as archives
import KBS_public_domain_binding as domains
from verify_inputs import NEW, checked, historical_graph, read_bound, require, schema

ROOT = Path(__file__).resolve().parents[2]
PINS_SHA256 = "d60886edc6cfb80695992d749aee9bbf95e2a3f3a8e780329c14226ec29aef08"


def binding_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def normalize(dataset, selection, historical, reference_digests):
    schema({dataset: selection}, historical)
    paths = selection["paths"]
    if dataset in NEW:
        key = NEW[dataset]
        size, digest = archives.EXPECTED[key]
        raw = read_bound(paths[0], digest)
        require(len(raw) == size, "SIZE_MISMATCH")
        members = archives.members(raw, key.endswith(".zip"))
        policy = domains.POLICY[key]
        bound = domains.bind(members, key, policy)
        bound["archive_sha256"] = digest
        require(binding_digest(bound) == reference_digests[key], "PUBLIC_BINDING_MISMATCH")
        records, _ = domains.records_and_metadata(members, key, policy)
        g = graph.main_graph(records, policy["n"], policy["cap"], policy["raw"], policy["edges"])
        output = graph.encode_edges(g.edges, False)
        require(graph.sha(output) == bound["canonical_index_edges_sha256"], "INDEX_BINDING_MISMATCH")
        return g, output, "fixed-reference-index"

    row = historical[dataset]
    raw = [read_bound(p,m["sha256"]) for p,m in zip(paths,row["alternatives"]["members"])]
    g, _, _ = historical_graph(row, raw)
    return g, graph.encode_edges(g.edges, row["profile"] == "A154"), row["profile"]


def destination(path):
    require(path.is_absolute() and ".." not in path.parts, "ABSOLUTE_OUTPUT_REQUIRED")
    parent = path.parent
    for item in (parent, *parent.parents):
        meta = item.lstat()
        require(not item.is_symlink() and not getattr(meta,"st_file_attributes",0)&0x400,
                "LINK_PATH_REJECTED")
    parent = parent.resolve(strict=True)
    require(parent.is_dir() and not parent.is_relative_to(ROOT), "OUTPUT_MUST_BE_OUTSIDE_CHECKOUT")
    for candidate in (parent,*parent.parents):
        require(not (candidate/".git").exists(), "OUTPUT_MUST_BE_OUTSIDE_CHECKOUT")
    require(":" not in path.name and path.name not in ("", ".", "..") and not path.is_reserved(),
            "UNSAFE_OUTPUT_NAME")
    return parent/path.name


def convert(dataset, selection, historical, reference_digests, output):
    output = destination(output)
    g, data, profile = normalize(dataset, selection, historical, reference_digests)
    with output.open("xb") as stream:
        try:
            stream.write(data)
            stream.flush()
        except OSError:
            stream.close()
            output.unlink()
            raise
    return dict(dataset=dataset,n=len(g.ids),edges=len(g.edges),cap=g.B0,
                profile=profile,indexed_sha256=graph.sha(data))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map",required=True,type=Path)
    parser.add_argument("--dataset",required=True,choices=("High","Primary","Enron","Algebra","Geometry","Senate","Music","W3C","CongressFull"))
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    try:
        pins=Path(__file__).with_name("binding_pins.json").read_bytes()
        require(graph.sha(pins)==PINS_SHA256,"BINDING_PINS_MISMATCH")
        config=json.loads(pins)
        selection=json.loads(checked(args.map).read_bytes())
        schema(selection,config["historical"])
        require(args.dataset in selection,"MISSING_DATASET")
        print(json.dumps(convert(args.dataset,selection[args.dataset],config["historical"],
                                 config["reference_digests"],args.output)))
        return 0
    except Exception as error:
        print(json.dumps({"status":"BLOCKED","error_type":type(error).__name__}))
        return 1


if __name__=="__main__":
    sys.exit(main())
