"""Blind G1 deck for Donnie task 054 (G1-AMENDMENT-2026-12-10.md). Each G1 star-sector's primary product is prepared exactly as frozen
Petrova 1.0.0 prepares it (stage2_search.prepare: product windows, catalogue eclipse windows and repeat lane under p1), then written TWICE
under random ids: real flux, and upside-down flux 2*med - f. The key (id -> tic, sector, sign) goes to D:\second-sun\data\g1_deck_key\
(closed to Donnie until his stage-1 list is hashed). The 6 known circumbinary hosts in G1 are left out (Donnie's rule).
Run with SS_SET=g1 VESPER_OPTS=c6,p1 from pipeline/. Usage: python build_g1_deck.py OUTDIR KEYDIR [N_TEST] [WORKERS]"""
import os, sys, json, secrets, pathlib, hashlib, multiprocessing as mp
import numpy as np, pandas as pd
sys.path.insert(0, r"D:\second-sun\pipeline")
KNOWN = {299096355, 158316612, 170348142, 164457525, 170344769, 122446960}

def work(row):
    import stage2_search as S2
    if not S2.S: S2._init()
    tic, sec, fn = row
    p = pathlib.Path(r"D:\second-sun\data\g1") / str(tic) / fn
    try:
        d, meta = S2.prepare(str(p))
    except Exception as e:
        return dict(tic=tic, sector=sec, file=fn, status=f"ERROR {type(e).__name__}: {str(e)[:80]}")
    if d is None:
        return dict(tic=tic, sector=sec, file=fn, status=meta.get("status"))
    t = np.asarray(d["t"], float); f = np.asarray(d["f"], float); ok = np.isfinite(t) & np.isfinite(f)
    t, f = t[ok], f[ok]; med = np.median(f)
    return dict(tic=tic, sector=sec, file=fn, status="ok", product=meta["product"], cadence_min=meta["cadence_min"], t=t, f=f / med)

def main():
    out, keyd = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); ntest = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    nw = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    out.mkdir(parents=True, exist_ok=True); keyd.mkdir(parents=True, exist_ok=True)
    b = pd.read_csv(r"D:\second-sun\research\audit-2026-10-23\best_per_star_sector.csv")
    cov = set(pd.read_csv(r"D:\second-sun\targets\g1_coverage.csv").tic.astype(int))
    b = b[b.tic.isin(cov) & ~b.tic.isin(KNOWN)].sort_values(["tic", "sector", "pri"], ascending=[True, True, False]).drop_duplicates(["tic", "sector"])
    rows = list(zip(b.tic.astype(int), b.sector.astype(int), b.file))
    if ntest: rows = rows[:ntest]
    key, skipped = [], []
    with mp.Pool(nw) as pool:
        for i, r in enumerate(pool.imap_unordered(work, rows, chunksize=4)):
            if r["status"] != "ok":
                skipped.append({k: r[k] for k in ("tic", "sector", "file", "status")}); continue
            for sign in (1, -1):
                bid = secrets.token_hex(5)
                f = r["f"] if sign == 1 else 2.0 - r["f"]
                np.savez_compressed(out / f"{bid}.npz", time_btjd=r["t"].astype(np.float64), flux=f.astype(np.float32))
                key.append(dict(id=bid, tic=r["tic"], sector=r["sector"], file=r["file"], product=r["product"], cadence_min=r["cadence_min"], sign=sign))
            if i % 200 == 0: print(i, "of", len(rows), flush=True)
    K = pd.DataFrame(key)
    K.to_csv(keyd / "key.csv", index=False); pd.DataFrame(skipped).to_csv(keyd / "skipped.csv", index=False)
    # Donnie's index: id, sector, cadence only (no tic, no product, no sign), shuffled
    idx = K[["id", "sector", "cadence_min"]].sample(frac=1, random_state=secrets.randbits(32)).reset_index(drop=True)
    idx.to_csv(out / "INDEX.csv", index=False)
    h = hashlib.sha256(open(keyd / "key.csv", "rb").read()).hexdigest()
    (out / "KEY-SHA256.txt").write_text(h + "\n")
    print(f"DONE: {len(rows)} star-sectors, {len(K)} files ({(K.sign == 1).sum()} real, {(K.sign == -1).sum()} upside-down), {len(skipped)} skipped; key sha256 {h}", flush=True)

if __name__ == "__main__":
    main()
