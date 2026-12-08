"""Restore pinned source files to their exact pinned bytes when they differ ONLY in line endings.

Claude, 8 Dec 2026. Why: a branch checkout writes index bytes (LF), but some sealed pins were taken from CRLF copies
(031 scripts, 24 Nov 2026) and others from LF copies. Recipe K's lock checks actual bytes, so a content-identical file
with other line endings is refused. This tool rewrites a file ONLY if its LF or CRLF form hashes to the pinned SHA256;
anything else is reported and left alone. It never changes content.

Usage: python restore_pinned_eol.py <source-check.json> <receipt.json>
  source-check.json: {"mismatches": [{"path": ..., "expected": <sha256>}, ...]} (as written by 048e_source_check.py),
  paths relative to the current directory (the worktree root).
"""
import datetime, hashlib, json, sys


def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    rows = []
    for m in d["mismatches"]:
        p = m["path"]
        b = open(p, "rb").read()
        lf = b.replace(b"\r\n", b"\n")
        form = None
        for name, nb in (("LF", lf), ("CRLF", lf.replace(b"\n", b"\r\n"))):
            if hashlib.sha256(nb).hexdigest() == m["expected"]:
                if nb != b:
                    open(p, "wb").write(nb)
                form = name
                break
        rows.append(dict(path=p, restored_to=form, expected=m["expected"]))
    failed = [r for r in rows if r["restored_to"] is None]
    rec = dict(time=datetime.datetime.now().isoformat(), restored=len(rows) - len(failed), failed=len(failed), files=rows)
    json.dump(rec, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(dict(restored=rec["restored"], failed=rec["failed"])))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
