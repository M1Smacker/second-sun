# RS-060 result under Amendment 2 (Claude, 3 Dec 2026, 4:23 pm)
**Plain verdict: DR4 stays WHO only.** No subset reaches 90% same period AND landing on at least 30 pairs.
- Bright subset G < 13, P > 5 d: 5,965 DR4 rows; 5,658 got a TIC from MAST TIC v8.2 by Gaia id (307 misses, carry-over UNCERTAIN); 22 dropped (one source, 2+ TICs).
- TTC4 + Prsa pairs 173: same period 60.7%, same AND lands 52.0%; among same-period pairs 85.7% land within half a width (1.0% on the other eclipse).
- Best group: DR4 radial-velocity flag 1, 53 pairs, same period 90.6% but lands 81.1% (fails). Period 5 to 7 d: 82.5% / 71.9% (57 pairs). Long periods worst (15 to 25 d: 21%).
- Shifted control (Amendment 2): 0.0% same period, OK. The old "TTC3 control" gives 47.7% same period here; TTC3 stars are real binaries, so it is not a negative control for a TIC-id join (Donnie pass 3 B2 was right); the shifted control replaces it.
- Compared with DR3 on the whole pool (C2: 56% same period on Prsa), bright DR4 is similar, not the 60 to 80% guessed before; not like for like (bright subset, id join).
- What it changes: WHEN still comes from our own TESS fit (T183 timing trials, FIX 112 measured clocks). DR4 rv flag 1 is a useful ranking hint, never a clock. FIX 105 and FIX 107 stay as written (time scale matters only if DR4 times are ever used).
Output: `c2_dr4_tic.out.txt`. Data: `data/t183_dr4_tic_2026-12-03` (1.5 MB, MAST).
