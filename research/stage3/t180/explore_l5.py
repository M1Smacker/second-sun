r"""T180, L5 only, exploratory, after explore.py. The fixed word can't change.
explore.py's one-period search is NOT usable: a period near 1.5 days would need many dips that aren't there, and its random comparison used a rougher grid, so chance was unfairly held back.
Leaving out the 2266.67 dip (a background problem there), the other five dips (lead included) fit about 15.1412 days, found by hand. This checks EVERY predicted time with light, including those with no dip.
A period found from these dips is sure to match them. Only the other predicted times test it."""
import csv, json
import numpy as np
import full_check as F
from explore import sectors_of, ppm

star, sec, c, dh, dep, *_ = F.LEADS["L5"]
d, P0 = dh / 24, 15.1412
secs, by = sectors_of(star)
print("predicted times every", P0, "d from the lead:")
for s, t, f in secs:
    for n in range(int(np.ceil((t[0] - c) / P0)), int(np.floor((t[-1] - c) / P0)) + 1):
        x = c + n * P0
        best = max((r for r in (F.strength(t, f, x + o, d) for o in np.arange(-.12, .121, .02)) if r), key=lambda r: r["snr"], default=None)
        z = F.strength(t, f, x, d)
        print(f"  sector {s}, t={x:.2f}:", "no measurement" if z is None else f"at that time {ppm(z['depth'])} ppm, strength {z['snr']:.1f}; best within 0.12 d: {ppm(best['depth'])} ppm, strength {best['snr']:.1f}")
r = json.loads((F.D / "L5.json").read_text())
near = r["pixel_detail"]["closest_gaia_to_fit"][0]
me = r["neighbours"]["target"]
nb = next(x for x in r["neighbours"]["stars"] if x["source"] == near["source"])
print(f"fitted place of the lost light: {near['arcsec']:.1f} arcsec from Gaia {near['source']} (RP {nb['mag']:.2f}, {nb['sep']:.1f} arcsec from the target's catalogue place, {100 * nb['ratio']:.0f}% as bright as L5)")
print(f"if that star dims, its own dip is about {100 * dep * 1e-6 / nb['ratio']:.1f}% deep (assuming the catalogue brightnesses)")
print("that star's place (2016):", round(nb["ra"], 5), round(nb["dec"], 5), "| L5:", me["source"])
pd = r["pixel_detail"]
print("offset", round(pd["off"], 2), "pixels; planted errors: middle", round(pd["err_mid"], 2), "95%", round(pd["err95"], 2), "largest", round(pd["err_max"], 2))
