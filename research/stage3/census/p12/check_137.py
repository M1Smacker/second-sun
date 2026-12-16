"""FIX 137 measurement (Claude, 17 Dec 2026): QLP Sector >= 94 quality bit 30 (value 2**29, high background per MIT QLP notes). Petrova keeps
QUALITY == 0? No: it uses lightkurve 'hard'. Count, for S94+ QLP tier-1 events of both arms (l11 dumps), how many in-event cadences (+-0.1 d) carry the bit,
and the share of all S94+ cadences that carry it (random-time harm of a mask)."""
import glob, numpy as np, pandas as pd
from astropy.io import fits
E = pd.concat([pd.read_csv(f) for f in glob.glob("data/census/l11/ev_c_census1*.csv")], ignore_index=True)
T = E[E.tier.isin(["1A", "1L", "1B"]) & (E["product"] == "QLP") & (E.sector >= 94)]
tot = flag = 0; ev = {"real": [0, 0], "flip": [0, 0]}
for r in T.itertuples():
    fs = glob.glob(f"data/census/lc/{r.tic}/hlsp_qlp*s{r.sector:04d}*.fits")
    if not fs: continue
    with fits.open(fs[0]) as h: t = np.asarray(h[1].data["TIME"], float); q = np.asarray(h[1].data["QUALITY"]).astype(np.int64)
    b = (q & (1 << 29)) != 0; tot += len(q); flag += b.sum(); i = np.abs(t - r.center) < 0.1
    ev[r.kind][0] += 1; ev[r.kind][1] += bool(b[i].any())
print(f"S94+ QLP tier-1: real {ev['real'][0]} events, {ev['real'][1]} with the bit in the event | upside-down {ev['flip'][0]}, {ev['flip'][1]}")
print(f"cadences carrying the bit in those files: {flag} of {tot} ({100*flag/max(tot,1):.2f}%)")
