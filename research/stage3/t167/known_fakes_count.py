r"""T167 step 1 (Claude, 30 Nov 2026, 3:18 am; the limits were written before any count): are there enough KNOWN fake dips for a pixel
trial on held dips? COUNTS ONLY, from D1's saved choosing-bench candidates (frozen B, design stars). No download and no pixel data.

A trial has to learn "real or fake" from dips whose answer does not come from their light shape. Otherwise it would only copy the checks
it is meant to replace. Allowed sources of a known fake (dip arm, SNR 7 or more, held, at least one of step, dump, gap_edge, ramp or
dominated, which are the checks that hold planets):
  K  it overlaps a spacecraft event listed in the release notes ('known', FIX 95).
  C  other stars of the same sector and camera dip at the same moment ('common').
  A  an asteroid passes the star at that time. This needs an orbit service, so only the ECLIPTIC part of the pool is counted here
     (|ecliptic latitude| under 12 degrees, where almost all asteroid crossings are). It is an upper limit, not a known fake.
Events at one moment on one camera share one cause, so moments are counted too (same sector and camera, within 0.25 d of the next).
ENOUGH (fixed now), K and C together: G2 (to learn from) at least 100 events from at least 20 moments; G3 (to check on) at least 40
events from at least 10 moments; and in each set no single moment holds more than 20% of the events.
COVERAGE: a check trained on K and C is only used for a hold type that has at least 30 known fakes in G2 and 10 in G3. The others are
reported as not covered, and nothing is claimed for them.
Not enough = no trial and no download.
Also printed: the same counts on the bump arm. If bumps are as common as dips, the 'common' flag marks shared noise, not fake dips only.
Run: .venv\Scripts\python.exe -I -B research\stage3\t167\known_fakes_count.py"""
import collections, json
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord

A = "D:/second-sun/data/astra/031/scored"
TYPES = ("step", "dump", "gap_edge", "ramp", "dominated")
MIN = {"g2": (100, 20), "g3": (40, 10)}
ok = {}
pos = {}
for c in ("g2", "g3"):
    t = pd.read_csv(f"D:/second-sun/targets/{c}_targets.csv", comment="#")
    low = {x.lower(): x for x in t.columns}
    ra, de = low.get("ra") or low.get("ra_deg"), low.get("dec") or low.get("dec_deg")
    if ra and de:
        b = SkyCoord(t[ra].to_numpy(float), t[de].to_numpy(float), unit="deg").barycentrictrueecliptic.lat.deg
        pos.update({(c, int(k)): v for k, v in zip(t[low["tic"]], b)})
print("stars with a position:", len(pos))
for c in ("g2", "g3"):
    cand = json.load(open(f"{A}/choosing-{c}-B.json", encoding="utf-8"))["candidates"]
    for arm in ("real", "flip"):
        held = []
        for e in cand:
            fl = {k for k, v in e["holds"][0].items() if v is True}
            if e["kind"] == arm and not e["options"][0] and e["snr"] >= 7 and fl & set(TYPES):
                held.append((e, fl))
        kc = [(e, fl) for e, fl in held if fl & {"known", "common"}]
        # moments: single linkage in time inside one sector and camera
        mom, last = {}, {}
        for i in sorted(range(len(kc)), key=lambda i: (kc[i][0]["sector"], kc[i][0]["camera"], kc[i][0]["center"])):
            e = kc[i][0]
            key = (e["sector"], e["camera"])
            if key in last and e["center"] - last[key][0] <= 0.25:
                mid = last[key][1]
            else:
                mid = len(set(mom.values()))
            mom[i] = mid
            last[key] = (e["center"], mid)
        n_m = collections.Counter(mom.values())
        top = max(n_m.values()) / len(kc) if kc else 0
        print(f"{c} {'dips ' if arm == 'real' else 'bumps'}: held with a planet-holding check {len(held)}; known fakes {len(kc)} "
              f"(listed spacecraft event {sum('known' in f for _, f in kc)}, shared moment {sum('common' in f for _, f in kc)}), "
              f"stars {len({e['tic'] for e, _ in kc})}, moments {len(n_m)}, biggest moment {100 * top:.0f}%; "
              f"by type " + ", ".join(f"{t} {sum(t in f for _, f in kc)}" for t in TYPES))
        if arm == "real":
            ok[c] = len(kc) >= MIN[c][0] and len(n_m) >= MIN[c][1] and top <= 0.2
            ok[c, "types"] = {t: sum(t in f for _, f in kc) for t in TYPES}
            have = [(e, f) for e, f in held if (c, int(e["tic"])) in pos]
            ecl = [e for e, _ in have if abs(pos[c, int(e["tic"])]) < 12]
            print(f"   asteroid pool (upper limit): {len(ecl)} of {len(have)} held dips with a position lie within 12 degrees of the ecliptic")
print("ENOUGH:", {c: ok[c] for c in ("g2", "g3")})
cov = [t for t in TYPES if ok["g2", "types"][t] >= 30 and ok["g3", "types"][t] >= 10]
print("hold types covered:", cov, "| not covered:", [t for t in TYPES if t not in cov])
print("RULE:", "enough known fakes: size the download and write the trial rules next" if ok["g2"] and ok["g3"] else "NOT enough: no trial, no download")
