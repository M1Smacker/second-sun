"""Gaia DR4 vari_eclipsing_binary, whole table, from ESA's official CDN (Donnie pass 6 lead, checked 3 Dec 2026 2:55 am:
1,788 Parquet files, 400,260,250 bytes). Replaces the stuck Heidelberg TAP queue. Resumable; checks every size and MD5."""
import hashlib, pathlib, sys, time, urllib.request
BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/" + (sys.argv[2] if len(sys.argv) > 2 else "VariEclipsingBinary") + "/"
OUT = pathlib.Path(sys.argv[1])
def get(u, tries=6):
    for i in range(tries):
        try:
            return urllib.request.urlopen(u, timeout=120).read()
        except Exception as e:
            print(time.strftime("%H:%M:%S"), "retry", i, u[-60:], e, flush=True); time.sleep(20 * (i + 1))
    raise SystemExit("FAILED " + u)
sizes = [l.split("\t") for l in get(BASE + "_data_file_sizes.txt").decode().splitlines() if l.strip()]
md5 = {}
for l in get(BASE + "_MD5SUM.txt").decode().splitlines():
    p = l.split()
    if len(p) == 2: md5[p[1].lstrip("./")] = p[0]
(OUT / "_data_file_sizes.txt").write_text("\n".join("\t".join(s) for s in sizes), encoding="utf-8")
done = bad = 0
for rel, size in sizes:
    rel = rel.lstrip("./"); f = OUT / rel
    if not (f.exists() and f.stat().st_size == int(size)):
        f.parent.mkdir(parents=True, exist_ok=True); b = get(BASE + rel); f.write_bytes(b)
    b = f.read_bytes()
    ok = len(b) == int(size) and (rel not in md5 or hashlib.md5(b).hexdigest() == md5[rel])
    bad += not ok; done += 1
    if done % 100 == 0 or not ok: print(time.strftime("%H:%M:%S"), done, "of", len(sizes), "bad", bad, flush=True)
print("DONE", done, "files,", sum(int(s) for _, s in sizes), "bytes, bad", bad, ", md5 listed for", len(md5), flush=True)
