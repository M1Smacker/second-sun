r"""T174, before the draw: how tall is the dip on the page? Every item with a picture is used, all four kinds together. Totals only. No item, kind or star is shown.
Dip height: the mean of the close-up's 6-minute steps in the bracket, against a straight line through the steps on both sides (1.2 to 3 half-lengths away).
The page's drawing area is 176 units high (2 x 8 x sigma). On a phone, one unit is about 0.9 pixels."""
import json
import numpy as np


def heights(x, line=True):
    p = np.array([np.nan if v is None else v for v in x["p2"]], float)
    t = x["t_lo"] + (np.arange(len(p)) + .5) / 240 - x["tc"]
    half = x["box_h"] / 48
    ok = np.isfinite(p)
    inn, out = ok & (abs(t) <= half), ok & (abs(t) >= 1.2 * half) & (abs(t) <= 3 * half)
    if inn.sum() < 3 or out.sum() < 10 or not (t[out] < 0).any() or not (t[out] > 0).any():
        return None
    base = np.polyval(np.polyfit(t[out], p[out], 1), t[inn])
    return float((base - p[inn]).mean()), float(x["sigma"]) * 16 / 176, p, t, half


if __name__ == "__main__":
    v, n = [], 0
    for c in ("g2", "g3"):
        for x in json.load(open(f"D:/second-sun/data/t174/panels-{c}.json")).values():
            if x:
                n += 1
                h = heights(x)
                if h:
                    v.append(h[0] / h[1])
    v = np.array(v)
    print(f"{n} items with a picture, {len(v)} measurable")
    print("dip height on the page, in units (176 = the whole area):", {f"{q}%": round(float(np.percentile(v, q)), 1) for q in (5, 10, 25, 50, 75, 90)})
    print("share of dips under 2, 4, 8 and 16 units:", [f"{100 * np.mean(v < k):.0f}%" for k in (2, 4, 8, 16)])
