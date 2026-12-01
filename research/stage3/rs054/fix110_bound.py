r"""FIX 110, cheapest check first (Claude, 1 Dec 2026): how many points of P could depend on QLP light from Sector 94 on?
Opens no light. Uses saved scores only (x4 rows, planet census: the 968 choosing planets and the 48.4 'found').
It counts found planets that keep no scored crossing at SNR 7 or more when
 (a) every QLP crossing from Sector 94 on is removed, or
 (b) each of those scores is multiplied by 0.884, the lower FIX 109 middle value (T 8.5 to 11.5), for every magnitude.
This bounds the loss of DETECTION behind today's tier 1 planets. It cannot see tier changes, agreement between products or event times.
RULE, written first: if (a) is under 1.0 point, FIX 110's light check waits until after the main faint-star work. If it is 1.0 or more, do it before T173.
Nothing is re-scored. Run: .venv\Scripts\python.exe -I -B research\stage3\rs054\fix110_bound.py"""
import sys
import numpy as np

sys.path.insert(0, "D:/second-sun/research/stage3/rs056")
from light_ceiling import buckets

pc, keys, star, m, faint, rows = buckets()


def pts(ks):
    n = np.bincount([pc[k]["bin"] for k in keys], minlength=5)
    v = np.bincount([pc[k]["bin"] for k in ks], minlength=5) if ks else np.zeros(5)
    return 100 * float(np.mean(v / n))


found = [k for k in keys if pc[k]["found"]]
assert len(keys) == 968 and round(pts(found), 1) == 48.4
late = lambda x: x["prod"] == "QLP" and int(x["sec"]) >= 94
seen = [k for k in found if any(x["snr"] >= 7 for x in rows.get(k, []))]
a = [k for k in seen if not any(x["snr"] >= 7 for x in rows[k] if not late(x))]
b = [k for k in seen if not any(x["snr"] * (0.884 if late(x) else 1) >= 7 for x in rows[k])]
every = [k for k in keys if k in rows]
print(f"found planets: {len(found)} = {pts(found):.1f} points; with a saved score of 7 or more: {len(seen)} = {pts(seen):.1f} points")
print(f"scored crossings (choosing planets): {sum(len(rows[k]) for k in every)}; QLP from Sector 94 on: {sum(late(x) for k in every for x in rows[k])}")
print(f"(a) found only through QLP from Sector 94 on: {len(a)} planets = {pts(a):.2f} points")
print(f"(b) drop under 7 if those scores are multiplied by 0.884: {len(b)} planets = {pts(b):.2f} points")
print("DECISION:", "the light check waits until after the main faint-star work" if pts(a) < 1.0 else "do the light check before T173")
