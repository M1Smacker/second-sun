r"""T176 step 1 (Claude, 1 Dec 2026): does a ready-made Eleanor-Lite file exist for our design stars? LISTING ONLY: header (HEAD) requests, no light.
Checks every design star-sector (Sectors 1 to 26) that has a planted crossing in the F2 census. A missing file is only 'not at the public path'.
Controls: TOI-1338, Sector 3 (we have that file) and the first file in MAST's Sector 14 script (both must exist), and a made-up star id in Sectors 3 and 20 (must give 404).
Per-star answers stay in data/eleanor-listing-2026-12-01/. Run: .venv\Scripts\python.exe -I -B research\stage3\t176\list_files.py"""
import collections, csv, json, pathlib, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/gsfc-eleanor-lite"   # the address in MAST's own bulk scripts
OUT = pathlib.Path("D:/second-sun/data/eleanor-listing-2026-12-01")


def url(tic, s):
    t = f"{tic:016d}"
    return f"{ROOT}/s{s:04d}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/hlsp_gsfc-eleanor-lite_tess_ffi_s{s:04d}-{t}_tess_v1.0_lc.fits"


def head(x):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url(*x), method="HEAD", headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
                return x, r.status, int(r.headers.get("Content-Length") or 0)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return x, 404, 0
            err = e.code
        except Exception as e:
            err = type(e).__name__
        time.sleep(3 * (k + 1))
    return x, err, 0


mag = {}
with open("D:/second-sun/targets/r1_targets.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(l for l in f if not l.startswith("#")):
        if r["list"] in ("g2", "g3") and r["design_seen"] == "1":
            mag[r["list"], int(r["tic"])] = float(r["tmag"])
need = {}
for camp in ("g2", "g3"):
    for l in open(f"D:/second-sun/data/fable/f2/census-{camp}.jsonl", encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            m = mag[camp, int(r["star"])]                 # a star outside the design list stops the script here
            for c in r["crossings"]:
                for x in c["files"]:
                    if 1 <= int(x["sec"]) <= 26:
                        need[int(r["star"]), int(x["sec"])] = m
real, real14, fake = head((260128333, 3)), head((7547487, 14)), [head((9999999999, s)) for s in (3, 20)]
print("controls: known file", real[1], real[2], "bytes | Sector 14 file from MAST's script", real14[1], real14[2], "bytes | made-up star:", [x[1] for x in fake])
if real[1] != 200 or real14[1] != 200 or any(x[1] != 404 for x in fake):
    sys.exit("STOP: a control failed, so a missing file would mean nothing")
got = []
with ThreadPoolExecutor(max_workers=2) as ex:
    for r in ex.map(head, sorted(need)):
        got.append(r)
        if len(got) % 100 == 0:
            print(len(got), "of", len(need), time.strftime("%H:%M:%S"), flush=True)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "head-results.json").write_text(json.dumps([[*x, s, n] for x, s, n in got]), encoding="utf-8")
print("star-sectors checked:", len(got), "| answers:", dict(collections.Counter(str(s) for _, s, _ in got)))
for name, lo, hi in (("under 12", 0, 12), ("12 to 14", 12, 14), ("14 or fainter", 14, 99)):
    for era, a, b in (("Sectors 1 to 13", 1, 13), ("Sectors 14 to 26", 14, 26)):
        g = [(x, s) for x, s, _ in got if lo <= need[x] < hi and a <= x[1] <= b]
        if g:
            ok = [x for x, s in g if s == 200]
            print(f"  magnitude {name}, {era}: files for {len(ok)} of {len(g)} star-sectors ({len({t for t, _ in ok})} of {len({x[0] for x, _ in g})} stars)")
print("total size if all were downloaded: %.0f MB" % (sum(n for _, s, n in got if s == 200) / 1e6))
