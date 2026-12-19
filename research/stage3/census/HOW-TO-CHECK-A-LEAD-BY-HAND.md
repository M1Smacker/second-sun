# How to check a lead by hand: TIC 445644876 (written for Ahmed, 19 Dec 2026)

This is your lead. Claude has not looked at its literature or pixels. Everything below you do yourself, with your own eyes and hands. Write what you find at the bottom of this file under "My notes".

Rule of thumb for the whole check: **a lead dies the moment one check kills it**. You only go on to the next step while it is still alive.

---

## Step 0. Read what Petrova saw

**Where:** `D:\second-sun\data\census\leads_c_census130_PRIVATE.csv`
**How to open:** right-click, Open with, Excel (or Notepad). Each row is one dip Petrova found. Find the rows where the `tic` column is `445644876`. There are two:

| column | row 1 | row 2 (your lead) |
|---|---|---|
| tier | 2 | **1L** (top tier) |
| sector | 18 | 18 |
| product | TESS-SPOC | TESS-SPOC |
| column | pdcsap_flux | pdcsap_flux |
| center (BTJD) | 1790.9839 | **1811.8069** |
| dur_h (hours) | 10.0 | **6.5** |
| depth_ppm | 6635 | **2632** |
| snr | 22.96 | **7.22** |
| rstar (solar radii) | 2.238 | 2.238 |
| rep_f, rep_s | 0.04, 0.50 | **1.25, 4.78** |

**How to read the columns:**
- `center` is the middle of the dip in BTJD (TESS days; BTJD = BJD minus 2457000).
- `depth_ppm`: how much light is lost, in parts per million. 2632 ppm = 0.26%.
- `snr`: how strong the dip is compared with the noise. 7 is weak, 20 is strong.
- `rep_f` and `rep_s`: the repeat test. Petrova folds the light at the star's own periods and asks "does a dip like this also appear at the same phase elsewhere?" `rep_f` is the fraction of the dip seen again, `rep_s` its strength. Caught if rep_f ≥ 0.5 and rep_s ≥ 8. Yours (1.25, 4.78) is suspicious but not caught.
- Also look at the columns `flags`, `common_n`, `common` (other stars with a dip at the same time: a spacecraft event), `ecl_d` (distance to the nearest eclipse of the star, if known).

The star's own clock is in `D:\second-sun\data\census\clocks_b130.csv`, row `445644876`:
- `status` REFUSE: Petrova could not time enough eclipses to trust a clock, so **its eclipses were NOT masked**.
- `P` = 23.13161 d and `T0` = 1805.82268 (from the light itself), `cat_P` = 12.94 d (catalogue period), `phs` = 0.5007 (secondary eclipse at half a period), `wp` = 0.3 d (eclipse width).

---

## Step 1. Size check (pen and paper, 2 minutes)

If the dip were a planet in front of this star, its radius would be:

    radius (Earth radii) = sqrt(depth_ppm / 1,000,000) × rstar × 109.08

(109.08 = Earth radii in one Sun radius.) Work it out with a calculator.

**How to read it:**
- Under about 22 Earth radii (2 Jupiters): a planet is possible. Go on.
- Over about 25: too big for a planet even at this smallest size. The real size is even bigger if light from neighbour stars is mixed in. **Dead: a star, not a planet.**

---

## Step 2. Is the dip just the star's own eclipse? (calculator, 5 minutes)

Work out where the dip falls in the binary's orbit:

    phase = ((1811.8069 − T0) / P) − (whole number part)

with T0 = 1805.82268 and P = 23.13161.

**How to read it:**
- Phase near 0.0 (or 1.0): primary eclipse. Near `phs` (0.50): secondary eclipse. "Near" means within half the eclipse width, i.e. within (0.3 / 2) / 23.13 ≈ 0.0065 in phase.
- If it sits on an eclipse: **dead**, a leftover of the star's own eclipse.
- Also try the catalogue period 12.94 d the same way (no T0 for it, so just note it).

---

## Step 3. Literature (browser, 20 to 30 minutes). Never skip this.

Star position (from the TIC): **RA 36.36160, Dec +55.61973**, Tmag 12.07, temperature 7484 K.

**3a. SIMBAD.** Open https://simbad.cfa.harvard.edu/simbad/sim-fbasic and type `TIC 445644876`, then Submit.
- If found: read "Object type" (EB* = eclipsing binary, ** = double star, etc.), all identifiers, and at the bottom "References". Click every reference. For each paper, read it fully (not only the abstract) and look for: a period, eclipse times, a third star, or a dip near BTJD 1811.8 (= BJD 2458811.8 = 24 Nov 2019).
- If "Identifier not found": go to https://simbad.cfa.harvard.edu/simbad/sim-fcoo, enter `36.36160 +55.61973`, radius `20 arcsec`, Submit. Any object inside 20 arcsec counts.

**3b. VizieR catalogues.** Open https://vizier.cfa.harvard.edu/viz-bin/VizieR. In "Target" type `36.36160 +55.61973`, set radius `10 arcsec`. In "Find catalogues" type each id below, one at a time, and press Go:
- `B/vsx/vsx`: VSX, the variable star index. Read Type (EA = eclipsing Algol-type, EW, ...) and Period.
- `I/358/veb`: Gaia DR3 eclipsing binaries. Read the frequency (period = 1 / frequency).
- `J/ApJS/258/16`: Prsa 2022, the TESS eclipsing binary catalogue. Read period and BJD0.
- `J/AJ/171/29`: Kostov 2026, TESS triple and quadruple stars (TGV). If listed, the dip may be a second binary in the same light: read its periods and eclipse times and see if 1811.8 matches.

**How to read it:** if any catalogue gives a second period, check by hand whether 1811.8069 lands on its eclipse times (same phase arithmetic as Step 2). A match: **dead, known**. If the star is a known triple/quadruple: very likely dead; note it.

**3c. ExoFOP.** Open https://exofop.ipac.caltech.edu/tess/target.php?id=445644876. Look for: TOI or CTOI numbers (already a planet candidate?), observing notes, the stellar radius (compare with rstar 2.238), and the list of nearby stars.

**3d. ADS full-text search.** Open https://ui.adsabs.harvard.edu and search `full:"445644876"`. Read anything that comes up.

Write in your notes what you read, even when it is nothing.

---

## Step 4. Look at the light curve (Python, 15 minutes)

You type these lines yourself, one at a time, into Python. Open PowerShell and start Python from the project's environment:

```powershell
D:\second-sun\.venv\Scripts\python.exe
```

You get a `>>>` prompt. Type:

```python
import lightkurve as lk, numpy as np, matplotlib.pyplot as plt
tic = 445644876 ; sector = 18 ; T0 = 1811.8069 ; dur = 6.5/24 ; Tecl = 1805.82268
print(lk.search_lightcurve(f"TIC {tic}"))
```

That table lists every light curve of this star (every sector, every product). **Note which other sectors exist**: you will use them in Step 7.

Now download the one Petrova used and look at it:

```python
lc = lk.search_lightcurve(f"TIC {tic}", sector=sector, author="TESS-SPOC").download()
lc = lc.remove_nans().normalize()
ax = lc.plot(); ax.axvline(T0, color="r"); plt.show()
ax = lc.truncate(T0-2, T0+2).plot(); ax.axvline(T0, color="r"); plt.show()
```

Each `plt.show()` opens a window; close it to continue.

**How to read it:**
- The whole sector: you will see the deep eclipses of the binary. The red line marks your lead. Is the lead dip clearly visible, or does it look like the other wiggles?
- The 4-day zoom: a real transit is a flat-bottomed (or U-shaped) dip with sharp edges and flat light on both sides. A slow wave, a single low point, or a dip that sits at the start or end of a gap in the data is suspicious.
- Compare with the raw light (before NASA's correction):

```python
raw = lk.search_lightcurve(f"TIC {tic}", sector=sector, author="TESS-SPOC").download(flux_column="sap_flux").remove_nans().normalize()
ax = raw.truncate(T0-2, T0+2).plot(); ax.axvline(T0, color="r"); plt.show()
ax = raw.truncate(T0-2, T0+2).plot(column="sap_bkg"); ax.axvline(T0, color="r"); plt.show()
```

- The dip should also be in the raw (`sap_flux`) light. If it is only in the corrected light: suspicious (the correction can create dips).
- `sap_bkg` is the sky background. If the background jumps up exactly at the dip, scattered light probably made the dip: **dead** (lesson L14).
- Quality flags near the dip (momentum dumps make fake dips):

```python
print(lc[abs(lc.time.value - T0) < 0.5].quality)
```

Any non-zero number there means the spacecraft flagged something at that time. Note it.

---

## Step 5. The pixel check: is the dip on YOUR star? (Python, 20 minutes)

This is the check that killed 4 leads on 18 Dec. TESS pixels are big (21 arcsec), so light from several stars falls on the same pixels. You will look at which pixels lose light during the dip.

Download a 15 × 15 pixel picture-movie of the sky around the star for this sector (about 5 to 30 MB):

```python
tpf = lk.search_tesscut(f"TIC {tic}", sector=sector).download(cutout_size=15)
tpf = tpf[tpf.quality == 0]
t = tpf.time.value ; f = tpf.flux.value
col, row = tpf.wcs.all_world2pix(tpf.ra, tpf.dec, 0) ; print("star at column", col, "row", row)
```

Make "difference images": for every pixel, the light just around the dip minus the light during the dip. Bright pixels in a difference image are the pixels that LOST light.

```python
def diffimage(T, half):
    inn = abs(t - T) < half
    out = (abs(t - T) > 0.3) & (abs(t - T) < 1.0)
    return np.nanmedian(f[out], axis=0) - np.nanmedian(f[inn], axis=0)

img = np.nanmedian(f, axis=0)
d1 = diffimage(T0, 0.4*dur)
d2 = diffimage(Tecl, 0.4*dur)
fig, ax = plt.subplots(1, 3, figsize=(15, 5))
ax[0].imshow(img, origin="lower"); ax[0].set_title("normal image")
ax[1].imshow(d1, origin="lower"); ax[1].set_title("light lost at the lead dip")
ax[2].imshow(d2, origin="lower"); ax[2].set_title("light lost at the star's own eclipse")
for a in ax: a.plot(col, row, "r+", markersize=15)
plt.show()
print("most light lost at row, col:", np.unravel_index(np.nanargmax(d1), d1.shape))
```

Now find which stars sit on the picture:

```python
from astroquery.mast import Catalogs
nb = Catalogs.query_object(f"TIC {tic}", radius=0.04, catalog="TIC")
nb = nb[nb["Tmag"] < 16]
for s in nb:
    x, y = tpf.wcs.all_world2pix(s["ra"], s["dec"], 0)
    print(s["ID"], round(s["Tmag"], 2), round(s["dstArcSec"], 1), "row", round(float(y), 1), "col", round(float(x), 1))
```

**Worked example (a closed lead, TIC 148582552, Sector 7, its dip turned out to be the star's own eclipse):** `howto_example_on_target.png` in this same folder. The middle and right pictures light up the same pixels under the red cross: the dip is on the star.

![on target example](howto_example_on_target.png)

**How to read the three pictures:**
- The third picture (the star's own eclipse) is your **control**: it shows the shape a dip on YOUR star makes on the pixels. It should be a bright blob on the red cross.
- The middle picture (your lead) should look **the same shape, in the same place**, only fainter (your dip is much shallower than the eclipse).
  - Same place as the control: the dip is on your star (or on a star closer than about 1 pixel = 21 arcsec, which the pixels cannot separate). The lead is alive.
  - Bright blob somewhere else, on another star from the list (compare its row and column): the dip belongs to that neighbour. **Dead.** Write down which star.
  - No blob anywhere, just speckle: the pixels do not show the dip. Then do the test below before deciding.
- The middle picture is noisy for a weak dip (snr 7). Use the colour bar or print the numbers around the star:

```python
print(np.round(d1[int(row)-2:int(row)+3, int(col)-2:int(col)+3]))
print(np.round(d2[int(row)-2:int(row)+3, int(col)-2:int(col)+3]))
```

**Per-pixel light curves** (a second way to see the same thing):

```python
tpf[abs(t - T0) < 1].plot_pixels(corrector_func=lambda x: x.normalize()); plt.show()
```

Every small box is one pixel's light for 2 days around the dip. Look for which pixels show the dip in the middle. They should be the pixels on and right around your star.

**"Would I even see it?" test** (do this if you saw no blob). Make your own light curve from the pixels on the star, then put a fake dip of the same depth in at the same time and see if you can see THAT:

```python
yy, xx = np.mgrid[:15, :15]
ap = np.hypot(yy - row, xx - col) < 1.5
mylc = f[:, ap].sum(axis=1)
fake = mylc.copy()
fake[abs(t - T0) < dur/2] *= 1 - 2632/1e6
plt.plot(t, mylc/np.nanmedian(mylc), ".", label="real")
plt.plot(t, fake/np.nanmedian(fake) - 0.01, ".", label="with fake dip (shifted down)")
plt.xlim(T0-2, T0+2); plt.axvline(T0, color="r"); plt.legend(); plt.show()
```

- Fake dip clearly visible but no dip in the real light: the dip is **not in the sky**, it was made by the light-curve processing. **Dead.**
- Neither visible: the pixels are too noisy to tell. The lead stays alive but weak.

---

## Step 6. Shape and timing checks (10 minutes)

Using the zoom plot from Step 4:
- **Duration:** a planet around a binary of this size has transits of a few hours to about 15 hours. 6.5 h is fine. Note it.
- **Shape:** V-shaped (pointed bottom) suggests a grazing eclipse of a star; U or flat bottom suggests a planet.
- **Odd timing:** a dip exactly 1 day or so after the star's own eclipse, on more than one star, has happened before (18 Dec: two such leads were both fake). Work out the time from your dip to the nearest eclipse of the star (the eclipse times are T0 + n × P, and T0 + phs × P + n × P for secondaries).

---

## Step 7. Does it come back? (20 minutes)

A transiting planet around a binary comes back, but not at a fixed spacing (its timing wobbles by hours to days). Still, look at **every other sector** from Step 4's list:

```python
for s in [ ... the other sectors you noted ... ]:
    x = lk.search_lightcurve(f"TIC {tic}", sector=s).download()
    if x is not None: x.remove_nans().normalize().plot(); plt.title(f"sector {s}"); plt.show()
```

**How to read it:** look for dips of the same depth (about 0.26%) and duration (about 6.5 h) that are not on the binary's eclipses. Write every candidate time down.
- Other dips like it at the star's eclipse phase or at a fixed period: probably a second binary or leftover eclipse. Check where they sit on the pixels too (repeat Step 5 for that sector).
- Nothing else anywhere: the lead stays a "single dip". It is not dead, but it cannot become a planet candidate without more dips.

---

## Step 8. Your verdict

Put one line under "My notes":
- **Dead (and which check killed it):** size, own eclipse, known in literature, neighbour star, not in pixels, background, spacecraft.
- **Alive, single dip:** passed everything but has only one dip.
- **Alive, repeats:** passed everything and more dips found. Tell Claude: this then goes to the two-key check (Claude plus you), never outside before your yes.

Then compare with Claude's checker: run

```powershell
D:\second-sun\.venv\Scripts\python.exe -I -B D:\second-sun\research\stage3\lead\lead_pix.py 445644876 18 1811.8069 6.5 2632
```

It prints the literature and the pixel label (ON, OFF, NOT-IN-PIXELS, UNSURE). Do this only AFTER you wrote your own verdict, so you are not influenced.

---

## My notes

(write here: what you read, what you saw in each step, your verdict)
