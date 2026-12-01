r"""T180 step 2, check 12 (reported only). 'saved': set B's accepted events on the four stars, from saved results (no light).
'cuts': how many of the lead's light points are left after Petrova's safe windows and eclipse cuts, in the light that found it. No search."""
import pathlib, sys
LEADS = dict(L2=(300446210, 93, 3832.702, 3.0, "tess*-s0093-*_lc.fits"), L4=(267542728, 74, 3337.770, 15.0, "*tess-spoc*s0074*.fits"),
             L5=(151267228, 61, 2966.266, 3.0, "tess*-s0061-*_lc.fits"), L6=(441794509, 49, 2661.547, 3.0, "tess*-s0049-*_lc.fits"))
if sys.argv[1] == "saved":
    txt = pathlib.Path("D:/second-sun/research/stage3/t174/count_reasons.py").read_text(encoding="utf-8")
    exec(compile(txt[:txt.index("acc, held, single")].replace("camp = sys.argv[1]", 'camp = "g2"'), "count_reasons", "exec"), globals())
    for n, (star, *_) in LEADS.items():
        for kind in ("real", "flip"):
            e = [ranked.loc[i] for i, a in flags.items() if a[0] and ranked.loc[i].tic == star and ranked.loc[i]["kind"] == kind]
            print("SAVED", n, kind, "accepted:", len(e), [(int(x.sector), x["product"], round(float(x.center), 2), round(float(x.snr), 1)) for x in sorted(e, key=lambda x: x.center)])
else:
    sys.path[:0] = ["D:/second-sun/research/stage3/t173"]
    import numpy as np
    import compare as C
    C.init("g2")
    for n, (star, sec, c, dh, pat) in LEADS.items():
        p = next(x for x in pathlib.Path(f"D:/second-sun/data/g2/{star}").glob(pat) if "fast" not in x.name)
        t0 = C.G["S2"].load(str(p), info=True)[0]
        m = C.masked(star, str(p), [])
        inside = lambda t: int((np.abs(np.asarray(t) - c) <= dh / 48).sum())
        print("CUTS", n, p.name[:40], "points in the dip: loaded", inside(t0), "| after the cuts", None if m is None else inside(m[0]), "| whole file", len(t0), "to", 0 if m is None else len(m[0]))
