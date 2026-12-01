r"""T180 step 1 (rules: RULES-2026-12-01.md): what do latest Petrova's saved results say about the four old G2 leads on design stars? Opens no light and changes no setting. Runs once.
It uses count_reasons.py's reason reader unchanged, with the known scorer (023_score.py, planets, V0, G2) and its guard on. Only the four allowed stars are printed, plus the G2 totals.
.venv\Scripts\python.exe -I -B research\stage3\t180\check_saved.py"""
import pathlib

LEADS = [("L2", 300446210, 93, 3832.702, 3.0, 12.5), ("L4", 267542728, 74, 3337.770, 15.0, 9.0),
         ("L5", 151267228, 61, 2966.266, 3.0, 8.4), ("L6", 441794509, 49, 2661.547, 3.0, 7.8)]
txt = pathlib.Path("D:/second-sun/research/stage3/t174/count_reasons.py").read_text(encoding="utf-8")
txt = txt[:txt.index("acc, held, single")].replace("camp = sys.argv[1]", 'camp = "g2"')
exec(compile(txt, "count_reasons", "exec"), globals())
n = collections.Counter((ranked.loc[i]["kind"], "accepted" if a[0] else "held") for i, a in flags.items())
print("G2 totals", {f"{k} {v}": c for (k, v), c in sorted(n.items())})
for name, star, sec, mid, dur, old in LEADS:
    e = ranked[(ranked.tic == star) & (ranked.sector == sec) & (ranked.kind == "real")]
    m = e[(e.center - mid).abs() <= dur / 48 + 0.1]
    judged = [i for i in m.index if i in flags]
    if any(flags[i][0] for i in judged):
        word = "STILL PASSES"
    else:
        word = "NOW HELD" if judged else "NOT JUDGED" if len(m) else "NOT SEEN"
    print(f"{name} | TIC {star} | sector {sec} | old strength {old} | {word} | saved real events in that sector: {len(e)}")
    for i in sorted(m.index, key=lambda i: (i not in flags, -m.loc[i, "snr"])):
        r = m.loc[i]
        what = "not judged" if i not in flags else "accepted" if flags[i][0] else "held: " + ", ".join(why[i][1])
        print(f"   {r['product']} | strength {r.snr:.1f} | length {r.dur_h:g} h | depth {r.depth_ppm:.0f} ppm | off by {24 * (r.center - mid):+.1f} h | {what}")
