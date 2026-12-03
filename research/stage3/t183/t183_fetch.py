r"""T183 Days 2 to 4 (Claude, 3 Dec 2026): QLP light for acquire30 per lane (amend2 draw), per DAYS2-4-LOCK.
  python t183_fetch.py train     every listed sector EXCEPT the latest (held-out) one; held-out never requested
  python t183_fetch.py heldout   only the latest listed sector; refuses unless predictions.csv and its sha file exist
Writes a manifest (tic, lane, sector, role, product, file or MISSING)."""
import sys, pathlib, time, concurrent.futures as cf
import pandas as pd, lightkurve as lk
R = pathlib.Path("D:/second-sun"); A = R / "data/t183_amend2_2026-12-03"; OUT = R / "data/t183_qlp_2026-12-03"
mode = sys.argv[1]; assert mode in ("train", "heldout")
if mode == "heldout":
    assert (OUT / "predictions.csv").exists() and (OUT / "predictions.sha256").exists(), "predictions not committed"
d = pd.read_csv(A / "draw_120.csv"); d = d[d.acquire30]
sec = pd.concat([pd.read_csv(A / "sectors_listed.csv"), pd.read_csv(R / "data/t183_day1_2026-12-03/sectors_listed.csv").query("lane == 'gaia'")])
sec = dict(zip(sec.tic, sec.sectors.astype(str)))
dest = OUT / mode; dest.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / f"fetch_{mode}.log", "a", encoding="utf-8")


def one(r):
    s = sorted(int(x) for x in sec[r.tic].split())
    want = s[-1:] if mode == "heldout" else s[:-1]
    rows = []
    for a in range(3):
        try:
            sr = lk.search_lightcurve(f"TIC {r.tic}", author="QLP"); break
        except Exception as e:
            time.sleep(10)
    else:
        return [dict(tic=r.tic, lane=r.lane, sector=x, role=mode, product="QLP", file="SEARCH_FAILED") for x in want]
    have = {int(str(m).split()[-1]): i for i, m in enumerate(sr.mission) if str(m).split()[-1].isdigit()} if len(sr) else {}
    for x in want:
        if x not in have:
            rows.append(dict(tic=r.tic, lane=r.lane, sector=x, role=mode, product="QLP", file="MISSING")); continue
        try:
            f = sr[have[x]].download(download_dir=str(dest / str(r.tic)), quality_bitmask="none").meta.get("FILENAME")
            rows.append(dict(tic=r.tic, lane=r.lane, sector=x, role=mode, product="QLP", file=str(f)))
        except Exception as e:
            rows.append(dict(tic=r.tic, lane=r.lane, sector=x, role=mode, product="QLP", file=f"FAILED {type(e).__name__}"))
    print(r.lane, r.draw_rank, r.tic, len(want), sum(not str(z["file"]).startswith(("MISSING", "FAILED", "SEARCH")) for z in rows), file=LOG, flush=True)
    return rows


with cf.ThreadPoolExecutor(4) as ex:
    out = [z for rows in ex.map(one, d.itertuples()) for z in rows]
m = pd.DataFrame(out); m.to_csv(OUT / f"manifest_{mode}.csv", index=False)
print(m.assign(ok=~m.file.str.startswith(("MISSING", "FAILED", "SEARCH"))).groupby("lane").ok.agg(["size", "sum"]), file=LOG)
