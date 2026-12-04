"""Synthetic prospective seal proof only. It cannot authorize or launch 044."""
import hashlib
import json
import re
from dataclasses import dataclass, replace

ROOTS = {"pipeline", "research", "targets"}
TEXT_SUFFIXES = {".py", ".md", ".csv", ".txt", ".json"}
RX = re.compile(r"[A-Za-z0-9_.-]+\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
def sha(b): return hashlib.sha256(b).hexdigest()
@dataclass(frozen=True)
class Record:
    kind: str
    path: str
    raw_hash: str
    blob_hash: str
    mode: str

def validate_path(p):
    chunks = p.split("/")
    if len(chunks) < 2 or any(not RX.fullmatch(c) or c.startswith(".") or c.endswith(".") for c in chunks):
        raise ValueError("path must be canonical relative project path")
    for c in chunks:
        stem = c.split(".")[0].casefold()
        if re.fullmatch(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])",stem):
            raise ValueError("unsupported Windows alias")

def check_one(r, raw, blob):
    validate_path(r.path)
    if not HEX.fullmatch(r.raw_hash) or not HEX.fullmatch(r.blob_hash):
        raise ValueError("malformed digest")
    if sha(raw) != r.raw_hash:
        raise ValueError("execution bytes drifted")
    if sha(blob) != r.blob_hash:
        raise ValueError("approved Git blob drifted")
    if r.mode == "exact":
        if raw != blob:
            raise ValueError("exact transform mismatch")
        return
    if r.mode != "lf-to-crlf" or r.kind != "tracked-source":
        raise ValueError("missing or unapproved explicit policy")
    if r.path.split("/")[0] not in ROOTS or "." + r.path.rsplit(".",1)[-1] not in TEXT_SUFFIXES:
        raise ValueError("transform not allowed on this path")
    text = blob.decode("utf-8",errors="strict")
    if text.startswith("\ufeff") or "\n" not in text or any(ord(c)<32 and c not in "\t\n" for c in text):
        raise ValueError("not approved non-BOM plain LF text")
    if raw != blob.replace(b"\n", b"\r\n"):
        raise ValueError("declared transform mismatch")

def check_membership(records, expected):
    paths = [r.path for r in records]
    if len(paths) != len({p.casefold() for p in paths}) or set(paths) != set(expected):
        raise ValueError("incomplete, duplicate or ambiguous membership")

def run():
    lf = b"x = 1\n# sample\n"
    crlf = lf.replace(b"\n",b"\r\n")
    p = "pipeline/shadow_fixture.py"
    q = "research/shadow_other.py"
    valid = Record("tracked-source",p,sha(crlf),sha(lf),"lf-to-crlf")
    make = lambda p,r,b,m="lf-to-crlf",k="tracked-source": Record(k,p,sha(r),sha(b),m)
    cases = [
        ("lf exact", make(p,lf,lf,"exact"),lf,lf,True),
        ("declared crlf",valid,crlf,lf,True),
        ("raw unexpectedly LF",valid,lf,lf,False),
        ("blob unexpectedly CRLF",valid,crlf,crlf,False),
        ("mixed checkout",make(p,b"x = 1\r\n# sample\n",lf),b"x = 1\r\n# sample\n",lf,False),
        ("extra content, new raw hash",make(p,crlf+b"x",lf),crlf+b"x",lf,False),
        ("extra content, stale raw hash",valid,crlf+b"x",lf,False),
        ("missing final newline",make(p,crlf[:-2],lf),crlf[:-2],lf,False),
        ("committed mixed text",make(p,b"a\r\nb\r\n",b"a\r\nb\n"),b"a\r\nb\r\n",b"a\r\nb\n",False),
        ("NUL in declared text",make(p,b"a\x00\r\n",b"a\x00\n"),b"a\x00\r\n",b"a\x00\n",False),
        ("invalid UTF8",make(p,b"\xff\r\n",b"\xff\n"),b"\xff\r\n",b"\xff\n",False),
        ("BOM denied unless exact",make(p,b"\xef\xbb\xbfa\r\n",b"\xef\xbb\xbfa\n"),b"\xef\xbb\xbfa\r\n",b"\xef\xbb\xbfa\n",False),
        ("unapproved suffix",make("pipeline/example.fits",crlf,lf),crlf,lf,False),
        ("private artifact transform denied",replace(valid,kind="artifact"),crlf,lf,False),
        ("path parent traversal",replace(valid,path="pipeline/../shadow_fixture.py"),crlf,lf,False),
        ("colon path alias",replace(valid,path="pipeline/a.py:x"),crlf,lf,False),
        ("invalid hash",replace(valid,blob_hash="alpha"),crlf,lf,False),
        ("unreviewed implied policy",replace(valid,mode="auto"),crlf,lf,False),
        ("old exact gate refuses CRLF",replace(valid,mode="exact"),crlf,lf,False),
        ("exact binary bytes",make("pipeline/file.bin",b"\x00\xff",b"\x00\xff","exact"),b"\x00\xff",b"\x00\xff",True),
    ]
    passes = []
    for title,r,raw,blob,expected in cases:
        try:
            check_one(r,raw,blob)
            got = True
        except ValueError:
            got = False
        assert got == expected,title
        passes.append(title)
    for title,rr,expected,accept in [
        ("exact paths", [valid,replace(valid,path=q)],[p,q],True),
        ("missing path",[valid],[p,q],False),
        ("unexpected path",[valid,replace(valid,path=q)],[p],False),
        ("case alias",[valid,replace(valid,path=p.upper())],[p,p.upper()],False),
    ]:
        try: check_membership(rr,expected); got = True
        except ValueError: got = False
        assert got == accept,title
        passes.append(title)
    print(json.dumps({"synthetic_cases":len(passes),"cases":passes,"scientific_scores_accessed":0}))
if __name__ == "__main__": run()
