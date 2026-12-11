#!/usr/bin/env python3
"""Read-only structural candidate audit; no extraction, no simulation, no selection."""
import argparse, collections, hashlib, io, json, os, pathlib, re, stat, sys, tarfile, zipfile

EXPECTED = {
 "phs-email-W3C.zip": (329845, "d3344c881da5b36842a55661267958902b7df6000163faf5883dfc6f817a68fa"),
 "congress-bills-full.tar.gz": (3142525, "a82d5ab1365542efc2094c444a4f0b6e5b5d3cc822d04a6ae8fc74a2673b470a")
}
LIMIT = 512 * 1024 * 1024
def require(ok, code):
    if not ok: raise ValueError(code)
def sha(b): return hashlib.sha256(b).hexdigest()
def load(path, expected):
    p=pathlib.Path(path)
    require(p.is_absolute() and p.is_file() and p.resolve()==p, "PATH_NOT_ABSOLUTE_REGULAR_NONSYMLINK")
    require(p.stat().st_size == expected[0], "RAW_SIZE_MISMATCH")
    data=p.read_bytes()
    require((len(data),sha(data))==expected, "RAW_HASH_MISMATCH")
    return data
def safe_name(n):
    q=pathlib.PurePosixPath(n)
    require(not q.is_absolute() and ".." not in q.parts and "\\" not in n, "UNSAFE_MEMBER_NAME")
def members(data, iszip):
    ans={}
    if iszip:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            require(sum(i.file_size for i in z.infolist())<=LIMIT,"UNCOMPRESSED_LIMIT")
            for i in z.infolist():
                safe_name(i.filename)
                if i.is_dir(): continue
                require(not stat.S_ISLNK(i.external_attr>>16),"SYMLINK_MEMBER")
                require(i.filename not in ans,"DUPLICATE_MEMBER")
                ans[i.filename]=z.read(i)
    else:
        with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
            total=0
            for i in t:
                safe_name(i.name)
                if i.isdir(): continue
                require(i.isfile(),"NONREGULAR_MEMBER")
                require(i.name not in ans,"DUPLICATE_MEMBER")
                total+=i.size
                require(total<=LIMIT,"UNCOMPRESSED_LIMIT")
                with t.extractfile(i) as f: ans[i.name]=f.read()
                require(len(ans[i.name])==i.size,"TRUNCATED_MEMBER")
    return ans
def pick(files, names, optional=False):
    hit=[(n,b) for n,b in files.items() if pathlib.PurePosixPath(n).name in names]
    if optional and not hit: return None
    require(len(hit)==1,"MISSING_OR_AMBIGUOUS_EXPECTED_MEMBER")
    return hit[0][1]
def lines(b):
    return [x.strip() for x in b.decode("utf-8-sig").splitlines() if x.strip()]
def ints(line):
    require(re.fullmatch(r"\s*[0-9]+(?:\s*,\s*[0-9]+|\s+[0-9]+)*\s*",line) is not None,"UNRECOGNIZED_INTEGER_RECORD")
    return tuple(map(int,re.split(r"[\s,]+",line.strip())))
def flat(b):
    return [v for line in lines(b) for v in ints(line)]
