#!/usr/bin/env python3
"""Bind a proposed public benchmark domain from immutable public reference archives.
Not an authorization, not a private-input reader, no selection or simulation.
"""
import argparse, json, pathlib, re, sys, math
import KBS_new_graph_structure_audit_R2 as r2

POLICY = {
    'phs-email-W3C.zip': dict(n=14317, raw=19821, edges=19821, incidences=44069, maxsize=25, large=0, cap=25),
    'congress-bills-full.tar.gz': dict(n=1718, raw=282049, edges=104039, incidences=2206825, maxsize=400, large=9972, cap=512),
}

def build_domain(records, p):
    es = tuple(sorted({tuple(sorted(set(e))) for e in records if len(set(e)) >= 2}))
    # This is the fixed reference universe, not a roster recomputed from a private neighbor.
    ids = tuple(sorted({v for e in es for v in e}))
    r2.require(len(records)==p['raw'] and len(ids)==p['n'] and len(es)==p['edges'], 'REFERENCE_COUNTS_MISMATCH')
    r2.require(sum(map(len,es))==p['incidences'] and max(map(len,es))==p['maxsize'], 'REFERENCE_STRUCTURE_MISMATCH')
    r2.require(sum(len(e)>50 for e in es)==p['large'] and all(2<=len(e)<=p['cap'] for e in es), 'REFERENCE_CAP_MISMATCH')
    index = {v:i for i,v in enumerate(ids)}
    mapped = tuple(tuple(index[v] for v in e) for e in es)
    enc = lambda rows: '\n'.join(' '.join(map(str,e)) for e in rows).encode('ascii')
    n=len(ids)
    return dict(n=n, edges=len(es), public_cap_proposed=p['cap'], branch='PM' if p['cap']<=50 else 'OCC',
        raw_id_roster_sha256=r2.sha('\n'.join(map(str,ids)).encode('ascii')),
        raw_to_index_sha256=r2.sha('\n'.join(f'{v}->{i}' for i,v in enumerate(ids)).encode('ascii')),
        canonical_raw_edges_sha256=r2.sha(enc(es)), canonical_index_edges_sha256=r2.sha(enc(mapped)),
        contiguous_zero_based=(ids==tuple(range(n))), contiguous_one_based=(ids==tuple(range(1,n+1))),
        configurations=[dict(K=k, epsilon=eps, esp_recurrence_updates=k*n-k*(k-1)//2, esp_allocated_cells=(n+1)*(k+1), sequential_candidate_visits=k*n-k*(k-1)//2) for k in (n//20,n//10) for eps in ('0.5','1','2','4','8')])

def records_and_metadata(files,key,p):
    if key=='phs-email-W3C.zip':
        records=[r2.ints(line) for line in r2.lines(r2.pick(files,{'email-W3C.txt'}))]
        addresses=r2.pick(files,{'addresses-email-W3C.txt'})
        # Count only; do not infer indexing or output labels, addresses, or README text.
        meta=dict(address_nonempty_lines=len(r2.lines(addresses)),address_file_sha256=r2.sha(addresses),
                  address_count_matches_n=(len(r2.lines(addresses))==p['n']))
        core=r2.pick(files,{'core-email-W3C.txt'})
        meta.update(core_file_sha256=r2.sha(core),core_nonempty_lines=len(r2.lines(core)))
    else:
        sizes=r2.flat(r2.pick(files,{'congress-bills-full-nverts.txt'})); flat=r2.flat(r2.pick(files,{'congress-bills-full-simplices.txt'}))
        r2.require(all(k>=1 for k in sizes) and sum(sizes)==len(flat),'NVERTS_SIMPLICES_LENGTH_MISMATCH')
        records=[]; pos=0
        for k in sizes: records.append(tuple(flat[pos:pos+k])); pos+=k
        times=r2.pick(files,{'congress-bills-full-times.txt'})
        r2.require(len(r2.lines(times))==len(sizes),'TIMESTAMP_COUNT_MISMATCH')
        label_files=[b for n,b in files.items() if re.search(r'node[-_]labels',pathlib.PurePosixPath(n).name,re.I)]
        meta=dict(timestamp_lines=len(sizes),label_file_count=len(label_files),label_nonempty_line_counts=[len(r2.lines(b)) for b in label_files])
    return records, meta

def bind(files,key,p):
    records,meta=records_and_metadata(files,key,p)
    result=build_domain(records,p)
    result['metadata_counts_only']=meta
    result['archive_member_metadata']=[dict(basename=pathlib.PurePosixPath(n).name,bytes=len(b),sha256=r2.sha(b)) for n,b in sorted(files.items())]
    return result
