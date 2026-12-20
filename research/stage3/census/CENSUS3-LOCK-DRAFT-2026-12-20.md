> **BINDING from 20 Dec 2026, 10:27 pm** (Ahmed: "start the census 3 pilot hunt ... on Petrova 1.8"). Petrova 1.8 (pinned_p18, FROZEN-pinned_p18.txt); light on D: (CENSUS_LC=D:/second-sun/data/census3/lc).

# Census 3 lock (DRAFT, Claude, 20 Dec 2026, 1:32 pm; becomes binding when Ahmed says go, before any Census 3 light is searched)

**Stars.** 3,224 detached eclipsing binaries from Donnie 066 (audited 20 Dec 2026, `research/DONNIE-AUDIT-066-census3-binary-clock.md`): strict lane 235, conditional 592, larger-planet 2,397; none of the 3,853 stars searched in Census 1 and 2; positive controls TIC 172900988 and TOI-1338 (TIC 260128333) excluded. Frozen copies: `data/census3_lists_2026-12-20/` (SHA256SUMS.txt).

**Batches** (`research/stage3/census/batch.py`, k >= 300): 300 = Donnie's pilot roster (36 ranked + 20 paired controls, all strict lane); 301 to 364 = every other star, lanes in order strict, conditional, larger-planet, each by its own rank, 50 per batch. Order is fixed now and never changed on results.

**Filter.** Petrova 1.7 (pinned_p17) if its T156 bench passes Ahmed's rule (top-tier loss vs 1.6 within what he accepted: L25's 3 of 551); otherwise Petrova 1.6 (frozen). The version is fixed before batch 300 starts and kept for the whole census; a new version mid-census means rerunning earlier batches on it, as in Census 2.

**Light.** SPOC 2-min, TESS-SPOC, QLP (same products as Census 1 and 2), stored on D: for now (`D:\second-sun\data\census3\lc\<tic>\`, `CENSUS_LC`; E: failed with a USB semaphore timeout on 20 Dec, move there once fixed); stars Donnie 067 already downloaded are reused after a file check. Clocks from the catalogue period seed plus the light (no catalogue T0 needed).

**Run.** `CENSUS_LC=E:/second-sun-data/census3/lc CENSUS_PIN=pinned_p17 bash research/stage3/census/run_batch.sh <k>`, then hunt_shared (L11) over the census, then `lead_batch.py` and hand checks (product depth, offset pattern, size, literature first) on every real tier-1. Pixel labels are advisory only. Plain verdict after every batch; leads stay private until two keys and Ahmed's yes.

**Scoreboard.** Real vs upside-down tier-1 per batch and pooled; a lead counts only after it survives every check.
