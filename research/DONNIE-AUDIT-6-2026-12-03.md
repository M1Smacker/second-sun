**Verdict: expand the set of binaries whose TESS data can actually reveal and verify a planet. First test new long-period hosts against additional seasons on permitted hosts, and add a separate rescue lane for physically compatible transit pairs. Do not spend the next month maximizing P alone.**

# Second Sun: Donnie Pass 6

Scope: [public main, 7d8cb7eada7531df711231c9f1e87d156243ac56](https://github.com/M1Smacker/second-sun/tree/7d8cb7eada7531df711231c9f1e87d156243ac56); completed TESS calendar through normal S110 plus special S1751 on **2026-12-02 UTC**, planned sectors only through the published date range. `research/stage3/t183/RULES-2026-12-03.md:26–35` already adopts the Pass 5 amendment. This report does not replace the approved draw, start a planet search, or authorize new fences. No FITS light or plots of any target were fetched or opened, no private notes or score key, no outside communications, no repo writes. Public catalogue crossmatches, on-chip predictions and propagation of published initial states are not searches. **CONFIRMED** = verified source fact or numerical calculation, not necessarily validated scientific generalization; **LIKELY** = inference with evidence; **UNCERTAIN** = unverified material assumption; **NOT TESTED** = proposed or unexecuted validation. All gains are expectations, not fractions of a planet physically discovered.

## Ranked decisions

| Priority | Decision | Why it could change discovery odds | Status and next gate |
|---:|---|---|---|
| 1 | Compare T183 new-host throughput with a new-season extension on permitted hosts using actual good timestamps. | 500 phase-ranked leads now exist; only 40 formally detached leads in the scored pool are available for a classification-first lane, and **none of the 500 was independently certified ready**. Illustrative 250 genuinely new suitable long hosts: ~0.68 confirmations; zero if there are no usable hosts of this kind. | **CONFIRMED** catalogue/phase screen; **NOT TESTED** readiness and yield. Freeze 40 comparisons, then time the first 10, no swaps. Tasks 1–2, 11–13. |
| 2 | Build a physically constrained rescue queue for two compatible events, with “uninformative alternate product” as a real outcome. | T109's known TIC 172900988 pair had recoverable QLP dip scores but Petrova held both. ~0.11 incremental confirmations on a modeled 500, before actual data gates. | **CONFIRMED** known loss; **NOT TESTED** incremental yield. Known S21 plus a clean design-star replay at fixed false-alarm workload. Tasks 4, 6–8, 16–17. |
| 3 | Use published forecast and recovery controls as controls, not as targets that override the fences. | Independent nominal propagation identifies an August 2027 Kepler-1647 conjunction and additional Kepler-47 opportunities. A nominal on-chip prediction is not a positive result. | **CONFIRMED** certain point-model intersections, **UNCERTAIN** posterior/window widths. G1/Fence A stays closed. Tasks 3–4. |
| 4 | Prefer small radii, good true apparent depth and an independent way to resolve one dip over another marginal P point. | Even with a 50/50 light split, 21/40 on-chip documented detached hosts give <1,000 ppm for a 6 R⊕ planet on either component. Similar magnitude and sector counts do not mean similar sensitivity. | **LIKELY** improvement; qualify on paired design examples, not hand-picked successes. Tasks 8, 10–12, 18. |
| 5 | Use ETV/apsidal tests to adjudicate selected leads; don't launch an ETV-only survey as the main CBP bet. | 156 bright allowed systems have projected timing opportunities, but seconds of actual precision and dynamical uniqueness are not established. | **CONFIRMED** catalogue geometry; **NOT TESTED** ~0.016 incremental corroborations under the example. Task 5. |
| 6 | Keep localized, unconfirmed archival leads separate from the hunt and from claimed planets. | Bounded ExoFOP/Planet Hunters intersection produced no clean bright long target. Candidate 319011894 is fenced. | **CONFIRMED** metadata intersection; true yield **UNCERTAIN**. Tasks 9–10. |

# Part 1. The ten requested tasks

## 1. Where are the missing TESS circumbinary planets?

### A denominator that exists

**CONFIRMED, published model versus catalogue.** [Kostov et al. 2020 §§1–6 and Tables 1–2](https://arxiv.org/pdf/2008.02756) start from a simulated ~476,000 eclipsing binaries at **Kₛ<15**, including hierarchical systems; borrowing Kepler's ~0.5% yield and applying a 28 d/175 d observing factor gives order 380 TESS FFI opportunities, including their 140±110 same-conjunction estimate. This is **not** the count of Tmag<13 planets in current TESS data. [Martin & Triaud 2015](https://doi.org/10.1093/mnras/stv121) and [Martin 2017, §4.2/Fig. 6](https://arxiv.org/pdf/1611.00526) distinguish projected orbital overlap over precession from actual crossings in finite data. [Davies et al. §§3,5–8](https://arxiv.org/html/2604.09435) searched 512 detached long EBs with one unconfirmed signal; their illustrative 0.61 or 0.43 recovery curves are for particular star, mass-ratio and durations, not transferable wholesale. [Armstrong Table 6](https://arxiv.org/html/1404.5617) gives 10.0% with 95% limits ~3.5–28% in the coplanar 6–10 R⊕, <300 d population; [Oddo §§VI.1, VI.4.3](https://arxiv.org/html/2610.22625) derive a 25.4% coplanar upper bound in a comparable radius/period cell, but on TESS M-dwarf binaries, a different sample. [Mogan & Naoz 2025](https://escholarship.org/content/qt2xt8b35j/qt2xt8b35j.pdf) motivates a possible short-period population difference; it does not measure the needed occurrence. Neither the all-sky **Tmag<13** EB selection function nor occurrence of planets on catalogue-missed hosts is measured here.

**CONFIRMED, computed finite frame:** union of [Prša v1](https://archive.stsci.edu/hlsp/tess-ebs) and [Kostov TTC Table 3](https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1/apjsade2d8t3_mrt.txt), no exact TIC overlap. 12,514 unique IDs, 5,966 have finite Pbin>0 and 0<Tmag<13, 3,733 after Prša morphology [0,.5) while retaining the photometric TTC3 lane (not all formally vetted detached). 1,282 are already in G1/G2/G3 (49/877/356). Remove one known planet host TOI-1338 in that frame: 3,732, including 1,281 listed and 2,451 unlisted; every **Pbin ≥7 d in this frame** is already listed. “Listed” does not mean all good seasons searched. The other confirmed TESS transiting CBP, TIC 172900988 b, is not in this frame or the frozen targets; at ~11.25 R⊕ it is also above the size cell anchoring this particular model. Both TESS discovery hosts are Tmag<13 in the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/): about 11.49 and 9.63. Do not subtract both from an incommensurate theoretical sample. See `targets/r1_targets.csv:9,1045` and `research/stage3/census_step1/t138-g-reach.txt:1–18`.

### Model with explicit failure boundaries

**CONFIRMED arithmetic, UNCERTAIN transfer.** Per host, integrate 48 log-midpoint period ratios 3–30, keep Pp between 20 and 300 d and above relative floor F; renormalize per host among accepted points. If none, contribution zero. Draw 256 common uniform conjunction phases. Compute N observed conjunctions in central time windows of official on-chip sectors (stop dates ≤Dec 2, S1751 included, S106 explicitly recovered from malformed calendar HTML; overlap intervals unioned). Geometry approximation g=(Pbin/Pp)^(2/3)/f, adapting [T138 source](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/census_step1/t138_g_reach.py#L1-L16). Multiply occurrence × g × Pr(N≥1) for raw windowed crossings, or × E[1−(1−r)^N] for recovered planets. For a confirmation planning weight, use the binomial probabilities for exactly one vs at least two recoveries separately. Independence of recoveries is a proxy, not established. No product completeness, inclination evolution, actual cadence windows, blends, or TESS selection function is assumed measured here.

| Scenario | η long / η short | F / geometry f / cap days | Per-crossing r by T<10,10–<12,12–<13 | Verification weights one / two+ | On-chip / recoverable / confirmation-weighted |
|---|---|---|---|---|---|
| Lower | .035 / .0035 | 6.9 / 2.2 / 18 | .35/.24/.13 | .08/.45 | 2.590 / 1.108 / 0.211 |
| Reference | .10 / .01 | 5.6 / 1.8 / 23 | .65/.43/.23 | .15/.70 | **11.125 / 7.495 / 3.083** |
| Upper stress | .28 / .028 | 3 / 1.5 / 26 | .85/.68/.45 | .30/.85 | 52.951 / 47.016 / 31.928 |

η is the chance a host has a planet in the assumed population; the short value is **an explicit prior** (not an incidence measurement). These are scenario extremes, not credible intervals. Reference before TESS calendar: **14.36** potentially geometrically visible planets; 11.13 with at least one nominal window. The already-listed part accounts for **8.969 / 5.880 / 2.297**, new IDs **2.156 / 1.614 / 0.786**. In this frame all of the new share is the short-period lane. Setting η_short=0 gives **8.749 / 5.705 / 2.215** overall and zero new under this model. Setting η_short=.10 gives **32.503 / 23.599 / 10.894** overall, of which **21.556 / 16.143 / 7.858** in unlisted systems. This swing is why “search the next 2,451” is not an evidence-based recommendation. The full IJspeert/spectroscopic expansion in Task 2 is **outside this finite-frame inference**, not part of its residual or a directly calibrated second population.

| Marginal dimension (do not add across dimensions) | Nominal on-chip | Recoverable | Confirmation-weighted | Weighted, already listed |
|---|---:|---:|---:|---:|
| Pbin <7 d | 2.375 | 1.789 | .868 | .082 |
| Pbin 7–<15 d | 6.516 | 4.218 | 1.662 | 1.662 |
| Pbin 15–<35 d | 1.952 | 1.274 | .466 | .466 |
| Pbin ≥35 d | .281 | .214 | .087 | .087 |
| Pp 20–<100 d | 6.006 | 4.290 | 1.934 | 1.162 |
| Pp 100–<200 d | 3.640 | 2.268 | .827 | .813 |
| Pp 200–<300 d | 1.479 | .936 | .322 | .321 |
| Tmag <10 | 3.155 | 2.631 | 1.157 | .936 |
| Tmag 10–<12 | 4.536 | 3.266 | 1.405 | 1.068 |
| Tmag 12–<13 | 3.434 | 1.597 | .520 | .293 |
| 1–2 geometrical sectors | .380 | .187 | .038 | .027 |
| 3–8 geometrical sectors | 6.612 | 3.983 | 1.346 | .866 |
| ≥9 geometrical sectors | 4.133 | 3.324 | 1.698 | 1.404 |

**Three candidate-location cells, reference on-chip metric:** all are Pbin 7–15 d, Pp 20–<100 d and 3–8 sectors: **Tmag 12–13: .888** (184/184 listed); **Tmag 10–12: .780** (168/168); **Tmag <10: .679** (151/151). The <7 d, Pp<100, faint, 3–8 sector cell follows at .678, only 13/813 listed, and is prior-driven. If optimizing likely **confirmation**, the top reference cells are 7–15 d/Pp<100/T10–12/≥9 sectors .280 (112/112 listed), 7–15 d/Pp<100/T<10/3–8 sectors .229 (151/151), and <7 d/Pp<100/T10–12/3–8 sectors .205 (61/656 listed, .192 outside). Exclude the short prior and the third becomes 7–15 d/Pp<100/T<10/≥9 sectors .191 (61/61). No inference that protected light is available for use. This model can prioritize a *partition*; it cannot tell us where an actual dip is.

**Decision:** measure whether the new long-binary lane delivered by Task 2 beats additional independently useful phases on permitted systems; avoid blind expansion into the short pool. **Expected gain:** illustrative 250 verified new 7–15 d hosts × .10 × .155 geometry × .80 exposure × .55 recovery × .40 confirmation ≈ **+0.68** (Poisson ~49% chance of at least one conditional on these assumptions). Oracle-best 250 unlisted from old frame only **+.162** in the reference scenario, zero if short occurrence vanishes. These are different candidate lanes, not an observed forecast. **Cost:** 1–2 analyst-days, ~4 h reviewer time, small initial sample instead of mass download. **Cheapest kill:** 40 allowed design comparisons, freeze grid and real data budget; if the purported 1.5× exposure gain exists only on paper or drops to ≤1× recovered-and-adjudicable trials per hour against comparator, stop the expansion recipe. No fenced light.

## 2. The new-host funnel: full OBAF release counted, 500 leads ranked, detachment/timing not presumed

**CONFIRMED, fixed selection and exclusion.** Tight lane 0<Tmag<12.0 and Pbin>7 d to match T183's amended bright recipe. Compare all **2,056** unique frozen TICs (G1 549, G2 895, G3 612, R1 same union; all 704 design rows included). `targets/{g1,g2,g3,r1}_targets.csv`, `targets/r1_targets.csv:2–9`. This is a public alternative queue, not an actual T183 draw or another plan already approved. Public source releases, not third-party headlines, provide these counts.

| Lane | Exact funnel, then reason not automatically ready |
|---|---|
| **CONFIRMED** [Prša v1](https://archive.stsci.edu/hlsp/tess-ebs) | 4,584 rows → 4,578 unique (948 old overall); slow 803 → 97 new; bright+slow 698 → 54 new; bright+slow+detached-like morphology [0,.5) 644 → **0** new. No new strong supply in this release. |
| **CONFIRMED** [TTC3](https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1/apjsade2d8t3_mrt.txt) | 7,936 distinct (612 old) → 1,397 slow → 785 new slow → 99 bright slow before exclusions → **0 new bright slow**. TTC3 alone doesn't give formal detachment. |
| **CONFIRMED** [TTC4](https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1/apjsade2d8t4_mrt.txt) | 2,065 unique (4 old across all) → 164 slow → **162 new slow**. More period fits in the table, but no Tmag or detachment shape. Independent [MAST TIC metadata](https://mast.stsci.edu/api/v0/) return 162/162 matched and **19** with 0<Tmag<12 (no MAST SPLIT flags among those 19); validation of light, detachment and secondary eclipse timing remains **UNKNOWN**. The strict IJspeert catch has 2 TTC4 IDs; that overlap does not make them ready. |
| **CONFIRMED** [CALNet export](https://github.com/wangleon/CALNet/blob/HEAD/outputs/newecl.dat) | 10,531 unique (71 old) → 10,460 not already exact-listed. Independent MAST TIC lookup matched all 10,531 IDs, 7,005 bright, **6,967 bright and off-list**; 111 bright-off-list have a TIC split/duplicate/artifact disposition. A published P>7 lead from other ingested routes exists for 515 of those, union over 506 IJs raw, 11 spectroscopy, 5 TTC4, 0 TTC3/Prša; overlapping counts. No CALNet-supplied validated clock or detached shape. Of the 631 new IJs strict candidates 84 are CALNet too; the final top 500 contains 72 cross-listed CALNet entries. Corroborating metadata, not 72 extra hosts or equivalent physical IDs. Full CALNet-only characterization **UNCERTAIN**; don't use G or V as Tmag. |
| **CONFIRMED** [IJspeert et al. §§2–4/A&A release](https://arxiv.org/pdf/2409.20540), [VizieR obaf-eb1](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J%2FA%2BA%2F691%2FA242%2Fobaf-eb1) | **All 69,057 distinct released raw rows parsed**, 335 exact old IDs. Bright and at least one slow year fit: 9,578 → 9,338 new. Slow periods matching to 0.1% in two distinct observing years: 1,117 → 1,029. Add finite positive epoch, both narrow/non-sinusoidal flags and consistent eclipse clock (phase residual ≤.025): 701 → **631 new provisional B**. The raw catalogue does not contain the authors' entire manual-characterized outputs for their 14,573 science subsample: this is not reproducing those manual cuts or proving detachment. A consistent half-period or even similarly mislabeled dominant eclipse can pass. |
| **CONFIRMED** [2026 spectroscopic EB study and Table S1](https://doi.org/10.3390/universe12110358), [machine-readable release](https://zenodo.org/records/23944330) | 280 → 249 formally classified detached → 83 bright slow detached → **42 off-list A** (48 old across all). A secure label from spectroscopy doesn't provide a TESS held-out clock, correct source aperture or enough noise margin. 41/42 with a modeled past pointing; 40 remain after the final MAST split quarantine, a sensible classification-first validation pool even though only 14 rank in the coverage-only top 500. |
| **CONFIRMED full EB release, cross-identification pending — Gaia DR4** [provider](https://gaia.aip.de/metadata/gaiadr4/vari_eclipsing_binary/) and [direct official CDN](https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariEclipsingBinary/) | Downloaded and read **1,788/1,788** official versioned Parquet objects (400,260,250 bytes, file lengths verified; manifest hash `82f6d0fa4758`). **2,392,500 unique DR4 source IDs**, no duplicate source IDs: **172,199** P>5 d (matches repo's expected count), **121,830** P>7 d, **1,796** also 0<Gmedian<12, of which **1,241** have both Gaia model depths >.005 mag, **1,572** classification score ≥.8, **356** the RV consistency flag 1 (three separate screens, not summed). These are G-band and Gaia model filters, not Tmag or a validated detached TIC match. ESA anonymous TAP returned queue cap 429, AIP maintenance, and ARI sync timed out on a restricted count. No public DR4→TIC or TESS held-out verification succeeded; **0 promoted**. The 1,796 is not a completeness cutoff for TIC Tmag<12: red targets can be brighter in TESS than G. DR4 release IDs must not be treated as DR2/3 IDs; use [DR3-neighbourhood overlap](https://gaia.aip.de/metadata/gaiadr4/dr3_neighbourhood/) only as a bridge or propagate positions with proper-motion uncertainties to a common epoch, audit multiple matches, and validate in TESS. Time reference is TCB; never import an absolute eclipse timestamp or its period alias from this partial read. `RESUME.md:1–12`, `research/stage3/t183/RULES-2026-12-03.md:23–30`. |
| **CONFIRMED public low-mass lane, uncertain cross-identification** [Oddo M&M catalogue full article §§2–4](https://arxiv.org/pdf/2508.13941), [Observables](https://content.cld.iop.org/journals/0004-637X/996/1/82/revision1/apjae0c0ft1_mrt.txt), [orbits](https://content.cld.iop.org/journals/0004-637X/996/1/82/revision1/apjae0c0ft2_mrt.txt), [physical models](https://content.cld.iop.org/journals/0004-637X/996/1/82/revision1/apjae0c0ft3_mrt.txt) | 1,292 rows per table; **1,291 unique I9 IDs**, with one duplicate quarantined from joins. 186 nominal P>7 rows, 181 off-list; 11 off-list bright T<13 and P>7, of which 3 paper T<12. **All 11 failed independent identity reconciliation**: exact MAST TIC lookups give positions ~21.8–168.7° from machine-readable coordinates, and none of the three paper T<12 retains <12 in MAST. This cannot be epoch drift given reported proper motions. Quarantine this download/version's IDs pending cross-reference by position/Gaia ID and author table lineage. It does not show the published systems don't exist. Magnitude and small model radii cannot salvage an inconsistent identity. |
| **UNCERTAIN other new catalogues** | [2026 eight new eclipsing binaries with light-time effects](https://doi.org/10.1051/0004-6361/202661027) is a selected ETV/multiple-star follow-up, not a clean broad detached supply. Keep potential outside-host entries in timing-only, not assumed photometric positives. Kepler/Kirk route in Pass 5 adds zero after bright/slow/morphology from repo crossmap; broader later catalogues and all physical aliases not exhausted. |

**CONFIRMED crossmatch and quarantine.** Raw IJs overlaps Prša/TTC3/TTC4/CALNet/spectroscopic = 1,203/0/195/1,593/124. The new strict B subset overlaps 1/0/2/84/3 respectively. Merge A and B by TIC retaining A provenance: 631+42−3=670 exact unique. Public comparison positions for 1,640 of old 2,056, zero candidate positions within 3″ of that subset; 416 old TICs lack reliable comparison here. Quarantine 26 candidates in possible same-aperture aliases (within 63″ and closely matching P or 2P within 0.1% relative; or ≤3″ regardless of P); leave 644, remove one without any past pointing, 643 = 41 A + 602 B before MAST. Exact [MAST TIC](https://mast.stsci.edu/api/v0/) lookup of all 670 then flags eight SPLIT systems among the otherwise eligible (1 A + 7 B, one of the latter also now T≥12); quarantine them all, leaving **635 = 40 A + 595 B**. Names-only/position checks cannot fully deduplicate physical systems with bad proper motions/common PSF, or prove binaries. An independent MAST positional check on all 670 returned catalogues matches every proposed object's coordinate within 0.75″, unlike the M&M table subset. Capture Gaia IDs/proper motions, duplicate-source flags, centroid evidence and trusted catalogue models before calling any additional B entry detached.

**CONFIRMED ranking proxy.** For each remaining host, intersect NASA [official pointings and date](https://heasarc.gsfc.nasa.gov/docs/tess/sector.html) with [tess-point camera geometry](https://github.com/christopherburke/tess-point) (local syntax-only import fix for a missing comma in the release; NASA RA/Dec/roll supplied explicitly). Read rows directly, including S106 despite missing HTML row tag; use normal S1–110 plus S1751, no S111 in progress. Center-cap each interval to 23 d, merge overlapping intervals, integrate 2,048 uniform orbital phases at 24 log-spaced Pp/Pbin=5.6–8. W1 and W2 are fraction with one+ and two+ **distinct** nominal conjunctions. Baseline assumes no project visits for these exact new IDs; subtract previously searched phase if alias/rerun known. Rank `0.30 W1 + 0.70 W2`, then harmonized MAST TIC Tmag, then TIC; the weights are an explicit confirmation-oriented choice, not per-star efficiency. Top 500 = **14 A + 486 B**; mean W1=.94243 and W2=.76129 (ranges .77311–1 and .38320–1), no data quality or orbital selection proven. Counts across source tags are overlapping; B clock residual is in phase, not measured predictive timing. Calendar exposure only, so prevent a claimed result based on it alone. Sectored files, timestamps, CROWDSAP/throughput, masks, radius, true binary period/width and detached identity need prospective independent checks.

**Strongest documented A options by pure score:** TIC 230128667 (T8.408/P9.974 d, W2=1.00), TIC 306384700 (T8.617/P8.192, W2≈.919), TIC 6926230 (T9.393/P7.158, W2≈.905), TIC 263931812 (T11.03/P18.242, W2≈.886). These are model labels and new exact IDs, not classified planets. Full 500 coverage ranks at the end of this file; distinguish the **40** with formal published detachment and modeled coverage from the **486 B** top-ranked provisional systems. The appendix shows all 40 A as their own qualification-first roster, with 14 matching the coverage-ranked 500. If Ahmed requires formally detached evidence before any live intake, cap at 40; do not pad to 500. Case-matched [spectroscopic catalogue](https://doi.org/10.3390/universe12110358) rows carry literature references to use for radii and primary/secondary clocks.

**CONFIRMED direct archived-sector check for the qualified A shortlist:** publicly queried MAST [TESScut sector metadata](https://mast.stsci.edu/tesscut/docs/) for all 40, all returned sector entries. Nine have different visit sets from the coarse geometry (283 geometry vs 292 archive-identified visits; 10 extra archive visits, one geometry-only S83 on TIC 428064231); mean W1/W2 shift from .624/.327 to .629/.333. Archive-derived A ranks in the appendix use these actual sector identities, still not valid cadence times or confirmed cutouts. Do this before paying for products. 38/40 published periods include a positive formal error; if propagated 4 yr with ideal fixed period, median timing drift from period error alone is ~0.86 min, two exceed 30 min and the maximum ~88 min. Missing epochs, apsidal drift and correlated ephemeris errors still require the held-out primary+secondary test. The 500 broader geometry ranks remain the same source/version; do not silently replace its whole baseline with the A-only MAST refinement.

**Input audit:** SHA-256 prefixes for exact source bytes: IJs `cd8fd08794ac`; Prša `97e81f6c0171`; TTC3 `e197c05c1672`; TTC4 `f5f27c251f53`; CALNet `773c84045c08`; spectroscopic `bb786692852c`; NASA calendar `bf57c2bec2ba`; TTC4 MAST snapshot `50824ea259c8`; CALNet MAST snapshot `cedf61b8cae6`; rank MAST snapshot `0658940601ee`; TESScut A `a1edbc9772c9`; M&M table prefixes `329575003369`, `79bb0a42db98`, `8d19a1e094b5`, M&M MAST `af143898fa10`. IJs raw flags in VizieR link above get reused in the order described. Classification and timing cut version is separate from any T183 scorer.

**Decision:** validate a small grade-A-first route while retaining the phase-ranked B queue as an independent prospecting resource, not modifying the T183 precommitted cohorts. **Expected gain:** if **200 of 500** genuinely pass validation and match Task 1's .10 occurrence/.155 geometry/.80 window/.55 recovery/.40 follow-up example, **+0.546** expected confirmations; if none pass, zero, and for bright OBAF stars the adoption could be worse than modeled. **Cost:** metadata shortlist produced; budget a 2–4 h identity/timing preflight for ten systems before estimating bulk review; 500 review attempts could be many days, not a promised throughput. **Cheapest kill:** freeze five A/five B and analogous extra-season comparators. Stop the recipe if true detached+stable eclipse provenance, incremental good phase, or actual apparent-depth recovery is insufficient at the comparable reviewer cost. Missing coverage or uncertain legacy alias counts as an unresolved failure, not assumed success.

## 3. Forecast the 14 confirmed transiting CBPs into TESS, 2025–2028

**CONFIRMED roster and method; UNCERTAIN prediction intervals where not printed.** [NASA Exoplanet Archive PS flags](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html) (`default_flag=1, cb_flag=1, tran_flag=1`) give 14 planets across 12 binary hosts. I intersected published midtimes or numerical point-model crossings with the [NASA HEASARC dates and spacecraft pointing](https://heasarc.gsfc.nasa.gov/docs/tess/sector.html). Use actual official RA/Dec/roll overrides in [tess-point](https://github.com/christopherburke/tess-point), not assumed original schedule; date-only boundaries are ambiguous at a transition, and the published schedule seen ends S134 Sep 13 2028. Nothing on Oct–Dec 2028 is certified from that calendar. This geometry cannot establish cadence, gaps, extraction or noise. All calculations used public tables/positions only; no observational files opened. In this section BTJD = BJD(TDB)−2457000 and calendar times are rounded labels, not a substitute for light-time correction in a proper fit.

**Numerical replay.** For Cartesian solutions use published barycentric masses/state and sign of the observer axis, Newtonian N-body integration with 4th order Runge–Kutta (0.0125 d nominal steps; interpolate the roots of projected separation derivative, test distance below summed radii and planet in front). For Kepler‑47 integrate the two stars and three planets together; for classical published Jacobi osculating elements, reconstruct hierarchical positions and velocities with the published epoch and angle convention before stepping. Require backtesting historical transits, not merely matching the quoted period. Finite light time, marginal median combinations, RV covariance, limb effects and unmodeled bodies limit reproduction; method does not fabricate a posterior where joint draws are unavailable. A smaller timestep tests integrator error only.

| Planet | Point-model/material source and intersections | Status |
|---|---|---|
| **TOI-1338 b** (TIC 260128333) | [Wang & Liu Table 3](https://arxiv.org/pdf/2404.18415): S89 **3744.4534±.0104** (2025 Mar 9), S93 **3836.9195±.0132** (Jun 10), S96 **3932.7322±.0183** (Sep 14), S98 **4025.5927±.0159** (Dec 16). Those uncertainties are published model σ in days. Remaining printed epochs give no matches inside geometry and issued dates through S134; 2028 Oct 17 is beyond issued end, not an off-chip adjudication. | **CONFIRMED** published forecasts intersect and T109 records S89/93/96 held, S98 accepted. G2 design_seen=1, `targets/r1_targets.csv:1045`. A future new transit not established. |
| **TIC 172900988 b** | [Kostov 2021](https://arxiv.org/pdf/2105.08614) six discovery solutions versus [Sairam et al.](https://arxiv.org/pdf/2310.07527) a separate RV 151.2±1.8 d fit; no fabricated combined posterior. Exact pointing: S21 and S44–47 only, none from 2025 through published S134, independent of orbit. | **CONFIRMED** geometry excludes planned transits through published coverage; **UNCERTAIN** crossing times in the absence of a validated joint posterior. Use existing S21 published control (not exact TIC in fences; historical T109, still fence-check positional alias before new access). |
| **Kepler-47 b** | [Orosz et al. 2019 Table 7 five-body initial state and Table 10 backtest](https://arxiv.org/pdf/1904.07255): S119 A **4593.78822** (2027 Jul 7); S121 A **4642.89824** (Aug 25); S126 A **4786.21538** (2028 Jan 15), B **4787.94342** (Jan 17); S127 grazing B **4834.30227**, A **4834.41916** (Mar 3). | **CONFIRMED, nominal geometry** only; 2027/28 timing and whether a grazing B dip is detectable **UNCERTAIN**. |
| **Kepler-47 c** | Same state: S119 B **4597.80653** Jul 11, B **4598.82235** Jul 12, A **4600.39706** Jul 13 and B **4602.68680** Jul 16, 2027. Adjacent crossings are not four independent conjunctions. | **CONFIRMED nominal**; flux and timing uncertainties not propagated. |
| **Kepler-47 d** | Same state; no 2025–Sep 2028 on-chip modeled crossings. | **UNCERTAIN** physical absence, no interval; conditional calculation only. |
| **Kepler-1647 b** | [Kostov 2016 Table 5 Cartesian and 7 midpoints](https://arxiv.org/pdf/1512.00189): six published future reference events reproduced ≤.020 d. S120 camera1/CCD2 (~203,231), **A 4635.0103** (Aug 17 12:14), **B 4638.8981** (Aug 21 09:32), **A 4640.1835** (Aug 22 16:23), 2027. Fourth A **4641.3388** (Aug 23 20:07) has no certified assignment on date-only S120/S121 boundary; not on S121 geometry. | **CONFIRMED** nominal arithmetic, **UNCERTAIN** uncertainty/cadences. **FENCE A**, `r1_targets.csv:305`, no light even when scheduled product arrives under current rules. |
| **Kepler-38 b** | [Orosz et al. Table 5](https://arxiv.org/pdf/1208.3712) Jacobi BJD2454970 replay matches seven recorded primary centers within ~.018 d; nominal **S125 A 4772.8158** (2028 Jan 2; camera4/CCD1 ≈427,913; b≈.59 normalized to Rp+R★). Compare original Kepler ~400–500 ppm; faint secondary, Kepler flux ratio ~0.0009. | **CONFIRMED** nominal geometry, **UNCERTAIN** timing. A rough period-only scale .04–.05 d per orbit ×~64 is ~2.6–3.2 d, not a posterior or scheduled window promise. **FENCE A**, `r1_targets.csv:214`. |
| **Kepler-453 b** | [Welsh et al. Table 4 Cartesian, BJD2454964](https://authors.library.caltech.edu/records/bsdy9-em515) reproduces earlier transit season approximately, no nominal crossings 2025–28. | **UNCERTAIN** posterior; **FENCE A** `r1_targets.csv:269`. |
| **Kepler-1661 b** | [Socia et al. Tables 4–5, BJD2454960](https://arxiv.org/pdf/2001.02840): nominal replay no crossings; published next season 2045. | **CONFIRMED** published next season in its stated solution, **UNCERTAIN** extrapolated uncertainty, not Kepler-1660 AB. |
| **PH1 b / Kepler-64 b** | [Schwamb §§6–7, Tables 2 and 7](https://arxiv.org/pdf/1210.3612): median nominal model (assumed negligible planet mass; no wide-binary perturbation) reproduces seven primary times within .0166 d; no 2025–28 crossing. | **UNCERTAIN** marginal medians are not joint draws. **FENCE A** `r1_targets.csv:307`. |
| **Kepler-16 b** | [Doyle/Welsh orbital comparison Table 1 and supplement](https://arxiv.org/pdf/1204.3955): Jacobi replay with the signed binary eccentricity term (e sinω≈−.15840) reproduces the last three published doublets within .016 d; no modeled 2025–28 crossing. | **UNCERTAIN**, no joint posterior propagation. **FENCE A** `r1_targets.csv:518`. |
| **Kepler-35 b** | Same [Welsh et al. publication](https://arxiv.org/pdf/1204.3955) Table 1 Jacobi median trial matches rough historical season limit, no modeled 2025–28 crossing. [Martin Table 2](https://arxiv.org/pdf/1611.00526) used a hypothetical earlier TESS schedule, not actual dates. | **UNCERTAIN** without joint orbital draws; don't quote old counts as a confirmed modern negative. |
| **Kepler-34 b** | [Welsh et al. Supplementary Table 1, author PDF](https://lss.fnal.gov/archive/2012/pub/fermilab-pub-12-882-ppd.pdf) gives signed planet Ω=−1.74°, lost in one text extraction. Corrected nominal Jacobi replay reproduces three historical conjunction pairs in [Kostov 2020 Table 1](https://arxiv.org/pdf/2008.02756) within 0.49 d. No nominal crossing in 2025–28: closest foreground separation 3.52 summed radii, 3.28–3.79 in eight one-parameter shifts of i, Ω, P and mean longitude. | **CONFIRMED** under sampled point models, **UNCERTAIN** joint coverage. No precision timing inferred from 0.49 d backtest. |
| **Kepler-413 b** | [Kostov et al. §§4.2–4.3 Tables 3–5](https://arxiv.org/pdf/1401.7275): consistent observer side and signed periastron vectors reproduce all 8 observed centers within 0.0101 d; use the standard eccentric anomaly conversion and confirm against observed timings rather than relying on transcribed Eq. 10. The legacy 2020 printed forecast differs by ~1.49 d from nearest nominal crossing. 2025–28 closest foreground approach 4.90 summed radii; one-at-a-time element shifts gave 4.17–5.01, no crossings. | **CONFIRMED** conditional model calculations, **UNCERTAIN** joint posterior and extrapolated times. Halving step shifts closest midpoint ~0.32 s, not an astrophysical uncertainty. |

For Kepler-47 on-chip timing: halving the integration step affects planned midpoints ≤.00022 d (~19 s), but reproduced overlaps vs the published earlier table differ by as much as ~0.21 d and printed Table 10 errors in its valid range are ~.04–.28 d. This exposes a *model* uncertainty, not justification to apply those errors as late posterior intervals. Require joint publicly available posterior chain or independent refit using *permitted* data, or give a wide “nominal, uncertainty not calibrated” planning marker; unknown does not mean zero. Kepler-47, Kepler-34/35/413/1661 were not exact TIC matches in the frozen target table; aliases/permissions still required before accessing new light. Forecast-only events shall not be counted as either true-positive or missed recovery without independent verification.

**Decision:** rebuild T184 as (a) verified existing two-system detection controls, (b) a prospective list clearly separated by fence/forecast confidence. **Expected gain:** **0 new planets directly** in known systems; if permitted controls lead to a measured +0.10 net conditional recovery on 200 new comparable hosts, illustrative gain **+0.124** from 200×.10 occurrence×.155 geometry×.80 window×.10×.50 confirmation. **Cost:** ~2–5 h control curation; many more hours to recover/re-fit unsupported orbital posteriors, wait for released observing windows. **Cheapest kill:** with no light, require every new nominal integration to predict archived published midtimes within an a priori uncertainty allowance; if not, exclude it. Then assess real controls at a locked false-alarm workload or stop using them to justify a new search. Never recover an apparently missing control by opening Fence A or B.

## 4. How the real TESS planets were found, and which choices would lose them

| Published case and discovery path | Petrova comparison from saved results and pinned code |
|---|---|
| **CONFIRMED — TOI-1338 b.** [Kostov et al. §§2–4](https://doi.org/10.3847/1538-3881/ab8a48). Planet Hunters visual EB classification; two unusual dips in Lightkurve 2-min data in S6 (~7.2 h) and S10 (~14.4 h), then an earlier dip in S3 with eleanor on 30-min FFIs (~9.6 h). Approx. 2,000 ppm; intervals ~93/95 d and changing durations, as expected for a moving star, not an ordinary constant-duration periodic train. Difference images, neighbor checks, spectra and a joint dynamical/light-curve model constrained the interpretation. Their adopted photometry used FFI PSF extraction for early coverage and 2-min postage stamps subsequently. | **CONFIRMED, saved T109** `research/stage3/T109-known-planets-2026-11-14.md:10–29`: S3 lacked a product in that test, S6 tier 1, S10 S/N 14.4 held near a momentum dump. Later S89/S93 held by “dominated”, S96 gap/step, S98 passes. Overall 4/13 at tier 1, not 13 independent hosts. Masking, coverage and hard data-edge guard can make a genuine multi-crossing pattern appear to be just one dip. |
| **CONFIRMED — TIC 172900988 b.** [Kostov et al. 2021 §§2,5–7](https://arxiv.org/pdf/2105.08614) searched the GSFC EB list visually, used eleanor with S21 30-min FFIs. BTJD 1883.37 (A) and 1888.30 (B); ~3,000 ppm each and about 9.6 and 6.48 h; separated by 4.93 d on opposite sides of the downlink, both during *one* conjunction. Consistent across tested apertures; pixel/photocenter and systematic checks, archival eclipse timing/apsidal advance and spectra plus a joint model. Discrete solutions are scientifically important; later RV period is different. | **CONFIRMED, saved T109** `:31–39`: old mask erased both; catalogue-mask correction and QLP restored S/N 8.3 and 15.7. Both stayed tier 2, one near ramp/gap/step; TESS-SPOC alternate S/N 1.5/2.4 is too noisy to be decisive but its “disagreement” could independently keep them out of tier 1. `pipeline/stage3_core.py:65–73,248–294`, `pipeline/stage3.py:60–85`. A promotion record requiring a clean single dip is implausibly strict for this real pair. |
| **CONFIRMED measurements; UNCERTAIN planet — Davies TIC 319011894.** [Davies §§2–6, Figs. 5–6](https://arxiv.org/pdf/2604.09435): S7 TESS-SPOC 30-min, candidate BTJD ~1495.8 and ~2,000 ppm in EB-like 2.2% light. A reliable tabulated duration was not identified. Mono-cbp applies quality/straylight, binary masks, 21 detrendings (retains signals robust in ≥18), consecutive sub-MAD points, morphology and baseline checks; inspected SAP/PDCSAP, background, pixels, centroid and CBVs for surviving candidates. The missing secondary and incomplete orbit interpretation matter. | **NOT TESTED**, exact TIC is **Fence B** at `targets/r1_targets.csv:1194`. No inference about whether Petrova would recover, hold or reject it. Mono-cbp is a parallel detection method not a calibrated uplift; its six reidentified TOI-1338 passages had separate product/straylight availability limits. Don’t assess using this light. |
| **CONFIRMED measurements; UNCERTAIN planet — Oddo TIC 5012780.01.** [Oddo et al. §§2–6](https://arxiv.org/pdf/2610.22625) TGLC S1–83 (S22 native 30 min); detrend and apply gap guards, boxcar 2–10 h, ≥60% of expected points, nominal S/N 10, modified flux/difference-image LEO diagnostics. Specific S22 event ~BTJD 1922, ~49,000 ppm, 2.69 h. Offset ~14.5″ is close to their 15″ threshold, and ~33.27 d derives from duration with assumptions, not a repeat or validated ephemeris. | **CONFIRMED** the 2.44 d binary is outside the current slow-binary select, despite exact TIC not in lists. **UNCERTAIN** detector response: shortest ~3 h in `pipeline/detect_v2.py:28–29`, `stage3_core.py:72–73`, but the large 4.9% event might well score in 3 h; no loss can be claimed without a valid test. This is a source-localization stress case, not a target for the bright ≤13 lane. |

More candidate cases and dispositions in Task 9. The small sample and partially replayed production path are not evidence for an across-survey probability.

**Decision:** prioritize local alternate-product logic and same-conjunction event evidence over uniformly relaxing masks or replacing Petrova. **Expected gain:** zero planets directly by checking already known controls; another illustrative 250 new hosts × .10 occurrence × .05 with at least one recorded physically usable transit × .20 incremental recovery × .50 confirmation ≈ **+0.125** (not additive to Task 6). **Cost:** 4–8 h using permitted T109 saved evidence and fixed synthetic controls before any new campaign. **Cheapest kill:** reproduce the S21 pair above the same useful-review burden with two or more realistic artifact pairs held out; if it fails or field work more than doubles, constrain or stop the rescue lane.

## 5. An independent channel: eclipse timing, apsidal motion and depth

**CONFIRMED, opportunity screen, not timing precision.** A catalogue-only join of all 704 permitted design G2/G3 IDs (420/284) with Prša and TTC3 recovered coordinates for 704; 338 had both catalogue depths ≥1% and positive finite widths and epochs. Test center±half width in completed, centered cap-23 d pointing windows; require ≥12 of each eclipse type and ≥30 combined, span ≥2×(7Pbin), ≥6/10 outer phase bins at Pout=7Pbin. **179** passed this geometry screen (106 G2+73 G3); **156** have Tmag<13, 118 <12, 42 <10. An apsidal sub-screen ≥8 of each, ≥2 years, (π/2)|secondary phase−.5|>.05 yields 109, 90 at Tmag<13, 61 shared with the <13 main timing shortlist. These are modeled opportunities, not healthy timestamps or measured jitter. Design examples TIC 50528312 (17/18 primary/secondary), 148612685 (18/18), 261332760 (178/178), 320913313 (30/28). Mechanism-sensitive forecasts must use actual eclipse timestamps and count measured precision by cohort. `targets/r1_targets.csv:2–9`, `targets/g3_targets.csv:1–4`, [Prša](https://archive.stsci.edu/hlsp/tess-ebs), [TTC3](https://content.cld.iop.org/journals/0067-0049/279/2/50/revision1/apjsade2d8t3_mrt.txt), [NASA sector calendar](https://heasarc.gsfc.nasa.gov/docs/tess/sector.html).

**CONFIRMED external evidence:** [Borkovits 2016 timing formalism](https://doi.org/10.1093/mnras/stv2530), [Mitnyan 2024](https://arxiv.org/pdf/2402.01486) (>3,500 north CVZ binaries to 135 fitted hierarchical-triple candidates), [Borkovits 2026 revisit](https://www.mdpi.com/2218-1997/12/4/107) (168 triple candidates, ≥66 confident stellar triples). [Goldberg et al.](https://arxiv.org/pdf/2308.09255) confirmed a **non-transiting** ~5 MJ body at 239.5 d using years of Kepler timing, 12 RVs and depth constraints; TESS contributed only two less precise eclipses. [Thornton et al. §§2–4, Table 1](https://arxiv.org/pdf/2512.07934) studied 1,590 Gaia DR3 EBs over ≥2 years; 36 residual precession sources, 27 planetary-minimum-mass *candidates*, 31 light-travel-time signatures. Exactly 24/27 outside our lists, three are **Fence B** (286310830, 396170777, 139699256). The public candidate subset does not come with predicted transits. Independent TIC 172900988 comparison gives (2.41±.11)×10⁻³ deg per binary cycle vs Kostov ~2.71×10⁻³. Those are useful validations of technique, not calibrated completeness on project stars.

**LIKELY sensitivity with explicit assumptions.** Fit both eclipses jointly in BJD(TDB), exposure integrating and fitting per-sector baselines/nuisance jitter; check integer cycles and aliases first. Common O−C = (O−C_prim+O−C_sec)/2 for common terms; differential = (O−C_sec−O−C_prim)/2 for apsidal-like opposite shifts. Dynamics/spot signals can affect both. Test genuine orbital/apsidal predictions on held-out epochs against spots, period drift, GR/tidal/rotation and stellar tertiary. Depth/duration trends help constrain nodal motion only after crowding/aperture/site effects. Two reductions of the same exposure are not independent timing observations.

- **Light travel time:** A ≲ (aout/c)(mp/Mtot) sin i; ~0.10 and 0.26 s per Jupiter mass at 70 and 300 d for 2 M☉, too small alone at typical TESS quality.
- **Periodic dynamical timing:** A≈C(mp/Mtot)Pbin²/Pout, C=.30 illustrative and can approach zero by geometry. For (Pbin,Pout)=(5,35),(10,70),(20,140),(20,300) d the scale is ~8.8,17.7,35.3,16.5 s per MJ. If timing jitter is 30 s and 30 independent phase samples, a nominal 5σ sinusoid amplitude floor ≈5×30√(2/30)=39 s, or optimistic ~4.4,2.2,1.1,2.35 MJ. Unknown trial periods, time correlation and gaps make this worse. An ideal eclipse effective timing error (σ_flux/depth)√(ingress time × cadence /2) gives 6.6 s for 5% depth, 1000 ppm, 30-min ingress and 2-min samples, not a demonstrated per-event error.
- **Apsidal sensitivity:** low-e differential timing (tII−tI)−Pbin/2≈(2Pbin/π)e cosω. Example near-coplanar quadrupole at Pbin10/Pout70, 2 M☉, 1 MJ gives ~0.096 deg/yr, or ~92 s/yr differential drift for e=.1 near ω=90°, zero first-order drift near ω=0°. Mass/distance³ degeneracy and eccentric/inclined tertiary alternatives matter. A residual rate or unexplained depth drift is not a CBP identification.

**Decision:** timing corroborates promising transits, not the primary hunt. **Expected gain:** timing alone yields **0 confirmed transiting** discoveries by definition; example cross-confirmed yield **+0.016** = 156×1% in-range giant occurrence×.20 timing recovery×.50 disposition×.10 independently visible transit. Not calibrated. **Cost:** ~20 h broad pilot under illustrative workload, against ~.0095 discoveries/h pair example in Task 6. **Cheapest kill:** 12 permitted design systems, ≤4 initial hours, alternate reduction, held-out epochs, timestamp-only 1/3/5 MJ plants; drop as broad route if fewer than six have ≤30 s honest residual scatter, if fewer than half the good hosts recover 3 MJ at 7Pbin under fixed clustered false alarms, or if simple spot/drift forecasts work as well.

## 6. Two transits during the same conjunction

**CONFIRMED case.** Task 4’s TIC 172900988 pair is 4.93 d apart, not a 4.93 d planet. Its initial published period family ~190–205 d on a 19.658 d binary is ratio ~9.7–10.4, **outside** the T183 5.6–8 planning grid. Equal-repeat BLS cannot extract that schedule: component projected positions, times, chords, velocities and TESS gaps all vary. [Kostov 2020 §§2–5, Tables 1–2](https://arxiv.org/pdf/2008.02756) describes two-transit kinematics and degeneracy. [Kostov 2021](https://arxiv.org/pdf/2105.08614) is the real demonstration. Their 140±110 estimate per simulated 476,000 Kₛ<15 EBs implies only .15±.12 raw geometric pairs for an arbitrary 500 from that particular model, not a prediction for our bright filtered hosts.

**NOT TESTED detector.**
1. Keep original signed event seeds and reason flags, including near-threshold and saved held events. For each pair test both A→B and B→A assignments using a binary-orbit posterior, not directionless sorting. Separately budget same-star multiple crossings; don't combine their false-positive trial counts with two different stars at will.
2. Near conjunction obtain v_x ≃ [x_j(t₂)−x_i(t₁)]/(t₂−t₁), P_circ ≈2πGMbin/|v_x|³; marginalized eccentric correction to this period is |(e_p sinω_p+sin(f_p+ω_p))/√(1−e_p²)|³ with appropriate viewing convention. For broad geometries integrate instead, testing both x/y tracks, foreground signs and stability. T14≈2√((R_i+R_p)²−y_i²)/|v_p,⊥−v_i,⊥|; δ_i≈(R_p/R_i)²×F_i/Ftotal with limb/dilution and finite exposure. Require a common radius and trajectory. For 2 M☉, ~197 d gives ~46 km/s; 4.93 d implies ~0.13 AU projected separation versus ~.18 AU binary, plausible but not a period derived from separation alone. A 5% velocity error gives ~15% period error; the published Kepler-34 shortcut can err close to 2× over precession.
3. Compare joint local likelihood to binary-only, two unrelated instrumental/photometric dips and false-star alternatives with shared covariance. Two independent compatible S/N5 events jointly give sqrt(25+25)=7.1, not 10. Measure false alarm at the host/template-family unit, both arms and binary-cycle/block-shuffled alternatives preserving edges, missing contexts and eclipse residuals. Alternative stellar assignment and same-camera coincidences are controls. Keep high-risk intervals as separate condition classes; do not remove global safety guards.

**CONFIRMED phase proxy, not physical pairs:** separately sampled using the exact top-500 coverage-only table in Task 2, 24 log ratios over 5.6–8 and 4,096 uniform phases: shrink each centered usable-proxy interval [a,b] to [a,b−Δ] so both crossings fit in **one** interval at a fixed lag. Mean W1=.942, distinct cycles W2=.761; pair opportunities for Δ=0.10,0.25,0.40 Pbin are .931,.909,.880. At ratio 8–12, Δ=.25Pbin gives .806. None of these top 500 has Wpair≥.25 but W2<.05; 496 have ≥4 predicted visits. A single 23-d interval at Pbin=10,Pp=70, Δ=2.5 gives Wpair=.293 and W2=0. Thus pairing improves classification/guard rescue on this top pool, not chiefly exclusive phases. A one-sector population can be different. Do not mistake a short interval geometry estimate for the probability either chord exists.

**Decision:** add a narrow paired-event escalation prototype, not a pair-only hunt or global veto relaxation. **Expected gain:** 500×.10 occurrence×.20 observable geometry×.909 window proxy×.25 both crossings physically and photometrically viable given eligibility×.20 incremental recovery×.50 confirmation = **+0.114** (η .02–.25 alone gives .023–.284). Other factors can erase it; not additive to finding the hosts. **Cost:** 4–8 h initial replay, ~12 h prototype if it works. **Cheapest kill:** published off-fence S21 plus 24 permitted design hosts with realistic two-event plants, indistinguishable edge/EB negatives and fixed star-level alarm/review burden; stop if S21 cannot be correctly escalated or the marginal physically-valid pair recovery is <20% at fixed workload. Keep known system out of tuning.

## 7. From FITS to tier: where a real planet can disappear

**CONFIRMED, scope.** Source audit at `7d8cb7eada7531df711231c9f1e87d156243ac56`. R1 invokes the 20-hour grid, primary search then SAP twin and unfilled PDCSAP check (`pipeline/r1_run.py:128–141`); frozen Petrova 1.0.0 has `c6+p1` (`:82–87`). Separately, B is the research comparison baseline: do not infer that experimental c1a/c2 or proposed 040c changes are deployed. “Lost” below means unavailable, not scored, not primary, in tier 2/3, or mismatched at readout; these are different outcomes. No light, fenced or otherwise, was opened or modified in this audit.

| Gate / exact range | What a real CBP could lose, and cheapest discriminating test |
|---|---|
| **CONFIRMED — acquisition and inventory.** `pipeline/g2_download.py:16,29–33,54–62`; `g2_download_sealed.py:17,30–35`; `g3_download.py:20,33–38`; `stage2_search.py:231–238`. | Historical G2/G3 downloaders restrict SPOC to 120 s and accept any exposure of TESS-SPOC and QLP. A missing product is not an astrophysical non-detection; the star-sector list is built from files that exist. Downloads resume by marker and size, not proof of target metadata/cadence provenance. Compare planned on-chip sectors with FITS inventory, inspect missing reasons against public metadata, and use a mocked 20-s/120-s catalogue with an expected-but-absent sector. Require explicit null rows rather than silent exclusion. |
| **CONFIRMED — loader and product identity.** `pipeline/audit_all.py:60–75`; `pipeline/detect_v2.py:35–75`; `pipeline/stage2_search.py:180–188`. | Classification depends on FITS columns/name, not a unique exposure mode. Two SPOC variants, updates of QLP, or family-matched files share the same key; last usable file overwrites earlier one. This can be reproduced with two stub products in reversed order, without running a transit search. Require immutable key (TIC, sector, pipeline, cadence, flux column, processing version, checksum), monotonic unique calibrated times, validated aperture/target identity and deterministic choice. Which actual star-sectors were affected is **UNKNOWN**. |
| **CONFIRMED — hard quality cut and flux choice.** `pipeline/detect_v2.py:44–75`; `pipeline/sap_twin.py:16–51`. | `hard` removes samples before events exist. QLP uses `sys_rm_flux` if present or `sap_flux`, not the more aggressively detrended column. PDC all-missing falls back to normalized SAP; partially missing PDC is filled with locally rescaled SAP. A junction can swallow or mimic a shallow dip, and a constant correction doesn't remove a neighbour's time-varying flux. Quantify response with matched 1/2/3 kppm dips in each column at the same times straddling fill, hard-flag intervals, plus out-of-eclipse periods. Use ingestion-era quality definitions and record individual quality bits including QLP v1/v2 changes, not “all safe” via a magic bit. Compare 100% expected throughput on clean fixtures before astrophysical tests. |
| **CONFIRMED — QLP safe-window cut.** `pipeline/stage2_search.py:144–170`; `pipeline/audit_all.py:78–109,119–135`; `pipeline/detect_v2.py:78–111`. | No own SPOC and fewer than two same sector/camera/CCD providers ⇒ no search; all neighbour windows intersect and first half-day of each intersection is cut; an own SPOC file gets a different route. An 8 h transit just after reacquisition can be entirely lost; intersecting an outlying star indiscriminately can remove clean QLP coverage. Own-file glob chooses the first match, not vetted cadence, and manifest function named `is_spoc2` actually tests basename, not header exposure. Replay own versus neighbour windows using authorized design-star aggregates or synthetic windows and isolate one discordant provider. Report incremental recovered exposure against event-local scattered-light/null alarms, not all-QLP on/off. |
| **CONFIRMED — eclipse censoring and clock.** `pipeline/petrova_mask.py:30–65,75–106,118–174,197–212`; legacy `pipeline/detect_v2.py:129–169`. | Fixed centres/widths plus propagated uncertainty, circular fallback (phase 0.5) if secondary incomplete; per-sector refit feeds phase-veto metadata, not catalogue windows. At true eclipses signal is deleted before scoring. Mask evaluates timestamp midpoints, not overlap of the exposure with eclipse. Repeat lane can remove sign-symmetric recurring runs near the binary period, including near-commensurate true conjunctions and chance alignments. Legacy folding can remove both real windows (T109 observed with older mask). Test pre-mask planted trapezoids or physical occultations straddling primary/secondary edges over realistic eccentric phase, ETV drift, plausible eclipse width, 30 min/200 s integration, and two genuine events at similar phase. Model in raw light jointly with the EB only in a separate, controlled lane; a bright CBP crossing a partly hidden photosphere is not always an additive decrement. No broad unmasking. |
| **CONFIRMED — minimum points, binning and coverage.** `pipeline/stage2_search.py:160–170`; `pipeline/detect_v2.py:173–219`; `pipeline/stage3_core.py:72–79`. | <200 before or after masking loses the whole product: at 30 minutes that corresponds to ~100 hours of exposure, at 200 s ~11.1 h, at 20 s ~1.1 h; none measure valid local in-/out-of-transit context. Biweight can attenuate long/near-gap dips and drops nonfinite flattened values. All ≤10 min cadences are binned to ten minutes; bins with <2 points are thrown out for <5 min cadence. A matched 8 h box needs ≥39/48 ten-minute bins or ≥13/16 half-hour bins; an exact 8 h matched template losing 2 h fails. Irregular cadence and bin origin can change this result. Test 6/8/14/20 h exposure-integrated shapes across a gap with 79/80/81% fill, verify cadence-independent outcome in clean white-noise conditions, then triangulate in actual design-background controls later. |
| **CONFIRMED — single trial threshold and greedy merge.** `pipeline/detect_v2.py:203–237`; active `pipeline/stage2_search.py:46–84`. | ≥20 valid box positions required; MAD of box means can be zero even when not all means are equal, yielding inf/NaN; `nan_to_num` can promote positive inf to a candidate. Main threshold is 7 on each individual box; two physically consistent 5.5σ crossings never enter retained candidates. A single grid (3–20 h) is not a requirement of real CBP physics; short, broad, grazing, asymmetric or smoothed events lose template response. Higher-score shape can suppress a narrower true transit within max-half-length + 0.1 d; within 20-h candidates that is up to 12.4 h. Test exact zero MAD, widths outside grid, a broad residual overlapping a real crossing, variable two-crossing depths and durations, and a matched nonphysical pair. Fit at predicted time as well as scanning; demand useful null/power, not merely higher reported SNR. |
| **CONFIRMED — one family allowed to count; same pixel data is not independent confirmation.** `pipeline/audit_all.py:136–158`; `audit_all_summary.py:19–28`; `stage3_report.py:13–34,76–97`; `sap_twin.py:77–88`; `stage2_search.py:197–210`. | “Best” prioritizes injected recovery from one central safe stretch then lowest 6.5 h noise; lifetime of a local 14 h crossing not represented, nor the opposite arrangement in a split transit. Non-primary real detections can vanish from the scoreboard; SAP twin only if best family SPOC/TESS-SPOC. A candidate in SAP can be associated with a different PDC event inside the generous radius. Forced `snr_near` maximizes over a window and other rows use max over products; a low-power comparison can punish; a neighbour/peak can wrongly “agree” as well. Use one-to-one matched event identities, exactly one vote per physical window with multiplicity calibration, and expected depth/uncertainty/attenuation rather than SNR <3 implying disagreement. Test QLP SS68-like alternate-only, SAP next to a distinct PDC peak, no alternate vs weak alternate vs powerful contradiction. |
| **CONFIRMED — hard tier gates on real-looking signals.** `pipeline/detect_v2.py:248–249,265–282`; `pipeline/stage3.py:59–85,118–141`; `pipeline/stage3_core.py:13–21,25–56,102–130,207–220,248–294`; `pipeline/stage3_report.py:46–72`. | Gap/dump flags, 1 d from resume, side-cover <0.5 or baseline lifted/depressed by >0.5 dip depth, common camera event, near eclipse/C5, repeat count and max-anywhere opposite sign all route to tier 2; some flag versions/scope vary. Example: a real dip compared with a completely unrelated strong bump *days away* goes tier 2 via `dominated`. Ephem vetting still centers the secondary on 0.5 even when the current catalogue mask uses its real phase; can both hold true dips at 0.5 and miss eccentric secondary leftovers. Stage 2 `flipmatch` is asymmetric (real checks nearby flip, flip is given empty list); common-moment update is both-arms, not a repair of `flipmatch`. A helper check failing may not emit measurements; “unknown” isn't confirmation. Test each flag independently with predeclared exact-boundary events and both signs; compare user time and false alarms for local checks, no unpriced universal guard removal. |
| **CONFIRMED — phase locking and output accounting.** `pipeline/stage3_core.py:223–245`; `pipeline/petrova_mask.py:220–239`; `pipeline/stage3_report.py:61–72`; `pipeline/stage2_search.py:173–188,207–227`; `pipeline/stage3.py:88–104,171–188`. | c6 compares across sectors at a whole-number period; p1 looks at binary-phase overlap, tolerates fairly different durations/depths; required partners can change based on unrelated sectors with events, not fixed observed exposure. Chance coincidences near a rational period ratio are real mathematical possibilities. A cached group returns solely because JSON exists and settings hash at orchestration doesn't enforce group-input content at the local skip; errors can be logged while final stage still prints DONE. Output rounds center and SNR, which matters if later thresholded again. Stub stale/malformed groups; force full expected-versus-written manifest accounting; test 5.6, 6, 7, 8 period ratios and sample phase changes under varying TTV, separate failed processing from no event. |

**CONFIRMED, real losses in committed results.** [T109](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/T109-known-planets-2026-11-14.md) lines 10–29 report TOI-1338 b as one planet recovered: S6/34/37/98 primary tier 1 out of 13 tested opportunity rows, S3 no file, S62 not found, S68 alternate-only, other flagged crossings as listed. Some dates are model-forecast targets checked retrospectively, not all independent confirmation. Lines 31–39 show the TIC 172900988 b counterexample: published crossings at BTJD 1883.37 and 1888.30 both searched in QLP and detected (SNR 8.3, 15.7), but ramp/edge/step hold both; TESS-SPOC gives SNR 1.5/2.4 and independently can tier-3 them if edge rules relaxed. This source calls it ~20× worse per cadence, not matched-timescale sensitivity. T109 bypassed some windows/camera/SAP checks (line 39); this was a partial replay, not a complete survey validation nor 1/2 population sensitivity. [Points Ledger](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/POINTS-LEDGER.md) lines 11–32 confirms the danger of blanket loosening: admitting scattered-light cadences raised upside-down alarm count 79→172 in the filed comparison; X1 +3.94 fresh points nevertheless failed the new-real-alarm rule. Don't count overlapping fixes twice.

**Decision / quantitative scenario / cost / kill test.** **LIKELY:** a candidate-centred escape lane, not globally lowering gates: use detection-power-aware product evidence plus locally modeled EB physics, publish all losing reasons, then use the same-conjunction score in task 6 as an additional route around *soft* flags. **NOT TESTED:** if a 250-host campaign holds 0.35 observable planets before these losses, and this lane uniquely rescues 15–30% while half survive confirmation, gain ≈ **0.026–0.053 genuine confirmed planets per campaign**; that is an assumption stress test, not a rate. Example effort: 1 day event receipts/fixtures and 2–4 days paired design-control assay (with scope approval, never fenced). Kill a variant if it cannot recover both TIC 172900988 events through the proposed lane, its public negative controls cannot be run, or it fails to rescue additional distinct shallow plants at a fixed predeclared unique real-like alarm/workload budget on a separate design sample. Use a rate floor worth the work before committing: “more tier 1” alone fails.

## 8. Which data product wins for 1,000–3,000 ppm, 8–14 h, Tmag 9–13?

**UNCERTAIN: there is no measured overall winner.** Pick the best *detectable depth and valid coverage* on a star-sector and duration, not the smallest time increment or the quietest-looking white curve. Distinguish release from cadence and target/sector eligibility. [NASA archive products](https://heasarc.gsfc.nasa.gov/docs/tess/data-products.html), [Sector 27 release](https://heasarc.gsfc.nasa.gov/docs/tess/sector27_summary.html) and [MAST QLP](https://archive.stsci.edu/hlsp/qlp): 30-min FFIs in S1–26, 10-min in S27–55, 200 s from S56 on. Fast target stamps started with S27 (available only for selected targets; no replacement for all FFIs). At 8–14 h these modes nominally have 16–28, 48–84 and 144–252 integrations respectively. 2-min stamps have 240–420 and 20-s stamps 1,440–2,520. With equal photons and gaps the shot-noise information largely depends on total exposure, not number of rows. Ingress/egress, duty, pixel read noise, aperture, systematics and cosmic-ray/quality handling change the actual answer; the pipeline's current 10-min bin limits direct gains from 20 s for detection. A 30-min full exposure would occupy at most 6.25% of an 8 h duration per bin; actual template mismatch depends on ingress, phase and data gaps.

| Product | Current prioritization and limitation |
|---|---|
| **SPOC 120 s SAP + PDCSAP** | **LIKELY first clean bright target product** when it exists; compare separate responses, not “PDCSAP is truth.” The older TOI-1338 account in `pipeline/sap_twin.py:1–5` says 4/8 in PDCSAP and 7/8 raw SAP in its historical test, the motivation for using both, not two independent observations. Better coverage and quality metrics matter, but PDC can erase a dip or SAP can contain trends. |
| **SPOC 20 s** | **NOT TESTED** for search completeness, **LIKELY** best as a *vetted timing/shape* product when already targeted. Do not fetch or promote worldwide to chase multi-hour SNR; current ingestion rejects it and a naive family overwrite is unsafe. First compare 20 s versus 120 s on the same Tmag/sector using exact response, native quality flags and identical effective exposure. |
| **TESS-SPOC (FFI SAP/PDC)** | **CONFIRMED** per [Caldwell et al.](https://arxiv.org/pdf/2011.05495), same product types sampled at FFI cadence; selection is historical and dependent on TIC, crowding and per-chip caps, so no file ≠ no light. Use as viable alternate product and raw-data cross-check. T109 is a counterexample to “SPOC-type is better by default.” |
| **QLP legacy apertures, S1–55 and S56–93** | **CONFIRMED** archive/cadence and pipeline choice: pre-56 SAP and preferential systematics-removed column afterward (`pipeline/detect_v2.py:39–65`). QLP can be the only usable light and was the source of both T109 recovered detector events for TIC 172900988. Professionally cheap broad coverage, but independent aperture tests and local masking are essential. Legacy documented heavily detrended 6 h case lost ~70% depth (`detect_v2.py:39–42`); that is why this isn't the chosen column, not an estimate of current 8–14 h losses. |
| **QLP S94+ / TGLC and standalone TGLC** | **CONFIRMED** [QLP Release Note 004](https://arxiv.org/pdf/2603.22236), §§2–3/Fig. 1: switched to Gaia-based ePSF decontamination, default 3×3 aperture and 1×1/5×5 checks; evaluation uses adjacent scatter in 30-min bins and periodic BLS cohorts, not near-eclipse long monotransits. [Han & Brandt](https://arxiv.org/pdf/2301.03704) §§4–6, Figs. 9–12 provide examples and precision gains under deblending; same FFI pixels and validation objects don't make it an independent telescope. TGLC historic products differ by era, so check MAST availability and aperture specifics. **LIKELY** useful for crowded or blend-suspect cases; not shown to beat the best EB light at these depths or durations. |
| **Eleanor / selective custom pixels** | **CONFIRMED** [Feinstein et al.](https://arxiv.org/pdf/1903.09152) methods define background, apertures, PSF and PCA alternatives. Its use in the real TIC 172900988 discovery [Kostov et al. §2.1](https://arxiv.org/pdf/2105.08614) is an excellent case-specific validation, not population dominance. Ready-made Eleanor does not improve on existing best in the committed test. Custom deblending or joint local sky/EB detrending can answer a *specific* source/coverage problem; do not build an all-sky re-extractor on the present evidence. |

**Quantify losses, don't combine incompatible denominators.**
- **CONFIRMED, on the historical G3 mix, not just Tmag 9–13:** [G3 result](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/G3-RESULT-2026-11-04.md) lines 24–38 gives approximate tier-1 recovery 3% at 1,000 ppm, 6% at 2,300, 17% at 4,000; median 8 h box noise 572 ppm; 784/5,634 **product reads** without safe windows (13.9%, not planet loss). Approximate nominal local SNR at that median is 1.75/3.50/5.24 for 1/2/3 kppm, versus threshold 7; attenuation worsens it. SNR≈depth/σ here is an illustration, not the full empirical efficiency curve or a 14 h estimate.
- **CONFIRMED, on faint-star miss pool, not general sample:** [RS-056](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/rs056/RS-056-RESULT-2026-12-01.md) lines 3–20 computes 10 h noise at Tmag 12–14 of 4.8, 7.0, 6.0 times its physical noise floor in QLP, TESS-SPOC, SPOC. Shared amplitude is 0.95 times better-product noise in pairs; photons alone do not explain it. Idealized perfect light +22.1 points to score 7, +16.3 after a scaling for checks; removing all product-specific noise only +5.0/+3.7. Neither include never-scored signals or new alarms; neither is a gain in actual P or proof that the wiggles are intrinsic. RS-057 and RS-059 did not establish the independent cause across QLP-only or highly blended stars (`research/stage3/rs057/RS-057-RESULT-2026-12-01.md:5–24`, `research/stage3/rs059/RS-059-RESULT-2026-12-01.md:7–22`).
- **CONFIRMED, 10 h matched-time assay:** [T176 step A](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/t176/STEP-A-RESULT-2026-12-01.md) lines 3–20 shows Eleanor/existing best **1.03 (0.96–1.08)**; vs QLP alone **1.11 (1.05–1.16)**; vs TESS-SPOC **0.97 (0.89–1.03)**; vs 2-min **0.87 (0.75–1.08)**. Its 274/365 matched star-sectors, 150 faint stars and deep binary eclipse proxy do not answer a 1,000 ppm trial on missing/shared timestamps. Earlier benchmark not a substitute for newer 200 s products.
- **CONFIRMED measurements / UNCERTAIN interpretation:** [FIX 109](https://github.com/M1Smacker/second-sun/blob/7d8cb7eada7531df711231c9f1e87d156243ac56/research/stage3/rs054/FIX-109-RESULT-2026-12-01.md) lines 3–21 gives legacy eclipse depth QLP/SPOC **0.999 (0.972–1.023)** for Tmag 11.5–14 on 17 stars; S94+ ratios **0.884 (0.871–0.929)** at 8.5–11.5 and **0.926 (0.898–0.942)** at 11.5–14 are exploratory. If the same attenuation with no noise change applied to a true 7.2σ transit, it would score 6.36 or 6.67. We don't know that it applies. `research/stage3/rs054/fix110_bound.out.txt:1–5` says 262/8,507 scored crossings from the new era, four relevant choosing planets = 0.39 P points of exclusive *detection* dependence, and zero newly under 7 in a simple 0.884 score rescale; this is not a future-project bound or new tier result.
- **CONFIRMED independent published benchmark, not platform ranking:** [Davies et al. Table 3](https://arxiv.org/pdf/2604.09435) on their own sample/preprocessing gives mono-cbp ~0.17±0.07 at 1,000 ppm, 0.30±0.10 at 1,500, 0.43±0.13 at 2,200 and 0.54±0.13 at 3,200 for durations under 0.85 d. Not a matched Tmag 9–13, 8–14 h slice against Petrova. Their Figs. 8–9 show detrending can substantially attenuate longer events. The same-task local T173 comparison failed its bump fairness condition and is **NOT TESTED** (`research/stage3/t173/RESULT-2026-12-01.md:5–30`); the apparent +5 percentage points is not a warrant to switch pipelines. Do not assume an upper-limit sensitivity number means a physically independent crossing was seen.

**Decision / quantitative scenario / cost / kill test.** **LIKELY:** freeze a duration-aware responsive family roster with valid windows and spend expensive pixels only where alternative products disagree and the source remains plausible. First use one authorized design sector per star (12 bright/clean, 12 near Tmag 11.5–13 or crowded, balanced across QLP era and availability), one fixed winner trained on a separate slice, 8/11/14 h exposure-integrated shape at 1/2/3 kppm on the same cadences plus product-exclusive good-time windows; measure event-level recovery by fixed likelihood+alarms and unique-planet simulated outcome. For a true aperture-response conclusion, plant on target pixels *before* extraction; if using released LCs only, inject with explicit calibrated per-product attenuation or label the test post-extraction. Record noise, transfer fraction, unobservable-time fraction and joint alarm rate; primary triage as `expected recovered shape amplitude / matched noise` *and* availability, and score the family union against actual human workload. **NOT TESTED scenario:** 250 hosts holding 0.35 photometrically available planets and a measured +5–15 absolute points detection probability at fixed alarms with 50% follow-up gives ≈ **0.009–0.026 confirmed planets per campaign**; an all-field custom rewrite is not worth that by default. Cost: ~1–2 days for paired released product comparison, add 2–4 days only for a predeclared pixel subset. Kill expansion if held-out matched precision/coverage does not improve for either shortlisted cohort, if the two published controls do not expose the known product differences, or if false alarms/review cost erase the recovered exposure. Hardware cadence alone failing is not evidence against better aperture selection.

**Full-text reading record for tasks 7–8:** retrieved the complete papers from the linked arXiv PDFs, consulted release/selection, extraction, injection methods and relevant results/figure tables in Caldwell et al. 2020, Feinstein et al. 2019, Han & Brandt 2023, QLP Release Note 004 (2026), Davies et al. 2026 and Kostov et al. 2021; Wang & Liu (2024) tables as independent timing context. This is a disclosure of checked sections, not a claim that every appendix calculation was independently reproduced. NASA/MAST product pages supply archive/cadence metadata.

## 9. Public leads other people have already flagged

**CONFIRMED, bounded metadata intersection.** Snapshot read: 14,529 distinct TICs from Prša v1 and TTC Tables 3–4. [Archive TOI table](https://exoplanetarchive.ipac.caltech.edu/docs/API_TOI_columns.html) selected `tid,toi,tfopwg_disp,st_tmag,pl_orbper,pl_tranmid,pl_trandurh,sectors,rowupdate`, 8,175 rows; [ExoFOP CTOI export](https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv), 5,139 rows. Exact-ID EB intersections: **286 TOIs on 268 EB IDs** and **377 CTOIs on 280 EB IDs**. After historical lists excluded: **180 rows on 173 TOI hosts**, **244 on 181 CTOI hosts**. A provisional Tmag<13 and signal-to-first-catalogue period ratio ≥3 screen (not a stability theorem) leaves two TOIs and three CTOIs. Both TOIs are known ordinary planets: [TOI-1232](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-1232) and [HD 15337 / TOI-402](https://doi.org/10.1051/0004-6361/202347759). The EB lookup at 4.756559 d for the latter actually matches its known inner planet, a counterexample to treating an EB tag as true physical classification. No clean new bright slow lead survives this bounded screen.

| Metadata only | Next disposition, and independent data if it matters |
|---|---|
| **UNCERTAIN** CTOI 211116547.01 | Tmag 12.853, ratio ~5.48, epoch BJD 2515659.192 (about 2175), no uncertainty, claimed depth 18.7 ppm and duration 32.4 h. Projected S13/92/94 doesn't rescue suspect chronology. Fix original source/epoch/product before any fit; binary is <7 d. |
| **LIKELY harmonic**, CTOI 229741985.01 | P=.608755 d vs Pbin=.173931 (~3.49997×); epoch falls near phase .4974 of Prša primary ephemeris, 3.78-min duration, morphology .675. Alternating binary phases and many sectors are not worldhunting evidence. See source catalogues for clocks/units; no light opened. |
| **LIKELY harmonic**, CTOI 253922296.02 | Period 9.425694 d ≈3.00034× Pbin 3.141546 d; epoch phase .50650. Its .01 clock nearly repeats primary (phase −.00029, P=3.140972). Public geometry S1/28/68/95/96/106 gives a potential independent fold against that null, not a new CBP lead. |
| **CONFIRMED public candidate, protected** TIC 319011894 | Davies S7 candidate; [TESScut metadata](https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=112.5082991743&dec=2.26079163263) shows S7 camera1/CCD1 and S87 camera1/CCD2, S87 an FFI opportunity not used in the paper. `targets/r1_targets.csv:1194` marks Fence B; **do not inspect its light or use as a control**. |
| **UNCERTAIN candidate** TIC 5012780 | Exact TIC not on project lists. [TESScut metadata](https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=175.5505824669&dec=33.2614137045) shows S22/49; both within Oddo's surveyed S1–83, no new released visit established. Very deep reported single dip and position marginal, binary only 2.44 d. Scope only a potential S22 localization exercise if approved, not a forecast. |
| **CONFIRMED vetted impostor examples** | [Davies §3.2](https://arxiv.org/html/2604.09435v1) discuss signals close to TIC 317015040 and TIC 261261490. In the first a much stronger EB lies 42.65″ away on TIC 317015048 (or the apparent period ratio is ≈1.62 if assumed same source); second ~3.5 d signal vs claimed binary ~113 d. These are useful predeclared controls; both target entries are design-marked (`r1_targets.csv:1054,1189`). |
| **CONFIRMED timing leads, not transit forecasts** | Thornton catalogue has 24 exact off-list candidates and three Fence B (Task 5). Oddo's likely stellar tertiary controls TIC 22457651 and TIC137809567 are off-list; first has S90/S101 additional relative to paper's S≤83, second no sectors after span from the metadata seen. Do not count either as a planet lead. |

[Planet Hunters TESS public Results](https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/about/results) community Objects of Interest section: 156 TIC-headed entries, 151 distinct, zero exact-ID overlaps with this particular EB union; published TOI-1338 discussed separately. **CONFIRMED** for that published page, not a corpus of all Talk or all public estimates. Nearby source/duplicate TIC aliases and other unused catalogues not exhaustive. No private lead was checked.

**Decision:** postpone a broad flagged-lead hunt; cap one allowed reference localization exercise if it pays for a validated check relevant to likely discoveries. **Expected gain:** **0 clean new priority candidates** here; real gain **UNCERTAIN**, example 3 dubious candidates×1% true×50% adjudication = **0.015** (pure planning, triage pushes against spending). **Cost:** 1–3 h for one reference, not full matching across Talk. **Cheapest kill:** original file provenance then binary-phase/independent-aperture localization of the exact event; kill if off target or recurs as the binary harmonic.

## 10. From a lead to a confirmed planet: a protocol Ahmed can use

**NOT TESTED as a Second Sun deployment. CONFIRMED precedents**: [TOI-1338 discovery §§2–5](https://arxiv.org/pdf/2004.07783), [TIC 172900988 §§2–7](https://arxiv.org/pdf/2105.08614), [Sairam et al. RV readout](https://doi.org/10.1093/mnras/stad3136), [Standing et al. BEBOP-1 c](https://doi.org/10.1038/s41550-023-01948-4). A journal case stands on alternative-hypothesis rejection, evidence for a planet-mass body and reproducibility. No universal minimum number of transit events. A single dip is a candidate.

1. **Freeze evidence before following up.** TIC, alternate IDs, Gaia epoch-correct position, dates in BJD(TDB), exact raw files/hashes, C/CCD, flags/aperture/version, expected/usable timestamps, controls, processing version and search trials. Save the whole event list for that target and the reasons for removal, not just a pretty dip. Make independent product choices before reading nominal timing. Fence-check exact and positional aliases before any light; lack of confidence is quarantine, not permission.
2. **Locate the lost photons.** On qualified public targets only, compare baseline-matched out/in differences using TPF or TESScut, fit PRF with location covariance on good exposures, run multiple apertures/exclusion islands, neighbors, raw SAP/background/straylight, momentum/gap and moving-object nuisance checks. Check ingress/egress outside gaps. A common pixel footprint means two alternate light curves are not independent confirmations. For every possible neighbor i calculate f_i=F_i/ΣF_ap including throughput, required true eclipse δobs/f_i. At equal throughput a fully eclipsing neighbor 6.75 mag fainter can make a 2,000 ppm apparent dip; no significant centroid displacement is **not** proof of host. Account for component F_A/F_B separately; Rp≈R_component√(δobs/f_component) first order. No double CROWDSAP correction. If apertures can't resolve it, keep ambiguous until targeted pixels/contrast imaging or high-resolution ground colors actually can.
3. **Try to kill the binary alternatives.** Fit binary primary/secondary and period aliases Pbin/2, Pbin, 2Pbin, odd/even and phase recurrence on held-out epochs, stellar variability, hierarchical triple dynamics, second blended EB, grazing eclipses & instrumental alternatives. Odd/even is a test for repeating false positives; it is not a requirement that a CBP repeat at a single linear phase. Preserve period aliases and uncertainties; an apparent gap is a lost test, not a non-event. Use blocked time/camera calibration, not a generic single-star FPP verdict.
4. **Make prospective dynamical predictions.** Fit exposure-integrated N-body photodynamics with primary/secondary occultation, two component fluxes, dilution, temperatures/limb or appropriate nuisance parameters, RV/ETV if available. Test dynamically stable posterior draws, component-crossing timings/durations/depths and detectable non-events on independent sectors. Compare EB+background, two EBs, stellar/brown-dwarf tertiary, and CBP with residuals and explicit priors/trials. Two same-conjunction transits plus independently discriminating timing/spectroscopy can be compelling; TIC 172900988 still admits multiple published period solutions. Never average 151 d and the six ~190–205 d models. Select the *next observation* by predicted separation of plausible models per observing hour, not just maximum transit probability. Publish ephemeris aliases and “absent but would have been detectable” calculations; hold out some verification.
5. **Check feasible RV before requesting it.** K≈28.43 m/s (Mp sin i/MJ)(P/yr)^(-1/3)(Mbin/M☉)^(-2/3)/√(1−e²). Example 1.5 M☉, P=150 d, near circular gives ~29 m/s Jupiter, ~8.7 Saturn, ~1.6 Neptune. Lower bound for 5σ at known period and white noise σ=5 m/s: N≈2(5σ/K)², ~17 visits for Saturn, ~500 for Neptune, *before* imperfect binary line separation, phase aliases, activity or correlated errors. Joint binary barycenter model or primary in SB1; avoid line overlap at conjunction and cover useful binary phases before fitting common velocity. Simulate realistic actual timestamps/rotation/residuals first. BEBOP T1338 c's HARPS/ESPRESSO measurement is proof of principle, not transferable completeness. High-resolution spatial follow-up and timing may be cheaper first.
6. **Ahmed's decisions only.** Approve gate, target identity, terms and candidacy wording; enlist collaborators/own communications, instrument applications and authorship/submission. No account, contact, post, TOI/CTOI or application here. [TFOP general membership](https://tess.mit.edu/followup/apply-join-tfop/) has a route, not guaranteed time. [ExoFOP community candidate rules](https://exofop.ipac.caltech.edu/tess/candidate_help.php) specify prior public evidence and parameter rules; get eligibility right and do not invent a period. [TESS DDT](https://heasarc.gsfc.nasa.gov/docs/tess/ddt.html) short-cadence requests depend on already on-sky sectors and lead time (nominal ≥6 weeks); not a repoint. [NASA Exoplanet Watch](https://science.nasa.gov/citizen-science/exoplanet-watch/how-to-contribute/how-to-observe/) can help with reachable windows/ground localization, not guaranteed shallow 14 h coverage. [LCO regular open access](https://lco.global/observatory/process/) is suspended 2026B–2028B, conditional Key Project/Director's paths only; [ESO DDT](https://www.eso.org/sci/observing/policies/ddt_policy.html) is not a route around normal urgency/allocation. Before public claims assemble raw-file/model/priors/trials/negatives, posterior samples or identifiable alternatives and a single independently reproducible figure under project signoffs.

**Decision:** pay for one on-target, discriminating event or dynamical test, not speculative telescope time for each tier-1 event. **Expected gain:** zero additional archival transit crossings from vetting itself; true additional confirmations **UNCERTAIN**, illustrative **+0.08 per escalated lead** = .20 true × (.60 ascertainment with follow-up−.20 without), not a measured candidate purity. **Cost:** 2–6 h initial review and 2–5 analyst-days modelling; days/weeks if archives lucky, often ≥1.5–3 planetary cycles, roughly 6–24+ months and 25–60 spectra for a favorable bright giant campaign; indefinite with one dip/no useful access. All are scenarios, not facility promises. **Cheapest kill:** fixed-window difference image or repeat at binary phase; before facility effort require simulated observations that materially distinguish plausible models.

# Part 2. Ten additional decisions I would test

All ten are hypotheses or design/calibration calculations, not ten promised gains. To make the numbers comparable I use a common illustrative **200 verified hosts** for tests on the same population. If 10% host a relevant planet and 20% of those present a potentially observable geometry, there are **4 geometry-eligible planets** before coverage, detector loss and confirmation. A method that adds 0.05 to the *joint* probability of usable window, recovery and confirmation adds 0.20 expected confirmed planets on that cohort. Where another denominator or prior is used it is stated. All planning increments are **NOT TESTED** and almost all overlap: never sum them. Expected gain can be zero. “Kill” means stop funding this approach, not repeal physical possibility.

## 11. Buy phase across seasons, not additional sector counts

**Why chosen.** Three contiguous sectors can add zero new conjunction phases at some periods; one later sector can fill the holes. The right comparison is a matched new host versus a new season on an already approved host, both costed before looking at events.

**CONFIRMED, worked example.** For Pp=84 d, two good contiguous 23 d intervals cover 46/84=0.548 of phase once and none twice. Add a third 23 d exactly 84 d after the first and W1 is still 0.548, while W2 rises to 0.274. Put the 23 d in an untouched phase instead and W1 rises to 0.821 but W2 remains zero. Under single/repeat confirmation weights 0.15/0.70, the repeated interval can be better than the new-phase interval even though it captures fewer new conjunction phases. Conversely, if follow-up is not needed and shallow isolated detections dominate, the added phase may be better. **CONFIRMED metadata simulation on all 500 Task 2 rows:** remove all sectors whose published start lies in each target’s last observed calendar year, then add that year back on the identical Pp/phase grid. Mean ΔW1=.062, ΔW2=.165; median .038/.150. 115/500 gain >.10 once, 305/500 gain >.10 twice, and 91 gain <.05 once but >.10 twice. This is a selected multi-season pool, not an estimate for allowed legacy hosts or actual usable visits. See NASA [sector calendar](https://heasarc.gsfc.nasa.gov/docs/tess/sector.html) and repo `research/stage3/t183/RULES-2026-12-03.md:26–35`. **NOT TESTED:** apply a common grid of stable periods and observed timestamp intervals, and compute the difference in *detected-and-confirmable* exposure for each new action conditional on the other sectors. Reserve a separate same-conjunction-pair column. Do not count a second product as another cycle.

**Decision:** alternate T183 new hosts with an allowed design-host extra-season arm; buy the larger incremental yield per hour. **Gain:** 200 × .10 × .20 × .40 (Δ usable phase) × .45 (recover) × .45 (confirm) = **+0.324** planning planets; if the measured increment is .10 the same arithmetic gives +0.081. **Cost:** 4–6 h metadata accounting, then timed samples. **Cheapest kill:** 40 permitted design rows, no light needed for initial phase geometry, then check timestamps of the chosen products on ten allowed rows; stop this lane if weighted usable Δ phase <.10 or doubled cost erases its lead.

## 12. Rank by apparent transit depth, not just magnitude

**Why chosen.** The IJspeert OBAF funnel targets more luminous stars; it can produce very clean data yet have smaller planet/host radius ratios. A bright long binary is not necessarily a good planet target. The spectroscopic catalogue supplies radii and luminosity/model constraints that generic TIC values may not.

**CONFIRMED physics, LIKELY lever.** For a 6-R⊕ planet transiting one star, delta ≈ (Rp/R★)² × F★/(FA+FB+Ffield). With F★ fraction .65, R★=0.85 R☉ gives ~2,730 ppm, versus ~790 ppm for R★=1.6 R☉. A brighter star at 1.6 R☉ could have worse transit S/N even if its 8 h noise is half as large. **CONFIRMED metadata calculation:** both published radii present on all 40 on-chip grade-A systems after MAST quarantine; medians 2.16 and 1.41 R☉. For Rp=6 R⊕ and a conditional 50/50 light split with zero field dilution, median A/B-like apparent depths by listed component are only **322/762 ppm**, and **21/40** would be under 1,000 ppm for crossings of either listed component; 37/40 have at least one such component. Equal flux is not measured and often false (a faint small companion can be much worse): this is an exposure-selection warning and why .55 recovery on 200 verified criteria is conditional. A second transparent sensitivity check using a flat 600–1,000 nm band, blackbody photon flux proportional to R²∫λ⁻⁴/[exp(hc/λkT)−1]dλ, no field light or limb darkening, yields a median component-averaged ~336 ppm on 38/40 with temperatures. Only 7/38 reach 1,000 ppm on either component; three on both. The best phase-only A target TIC 230128667 gives ~298 and 272 ppm; TIC 395182898 gives ~798 and 809 ppm with W2 .776, a better first side-by-side depth test at similar Tmag. TIC 39022841 gives ~1,424/1,552 ppm with much poorer W2 (.16), a plausible single-dip contrast. Do not treat flat-band blackbodies as measured TESS dilution or transfer. Compute both stars' flux shares in TESS band, not two independent generic TIC priors. Rank a posterior integral over radius and dilution rather than substituting reference radii; report a missing-radius band. [Spectroscopic EB catalogue](https://doi.org/10.3390/universe12110358), [Han & Brandt TGLC methods](https://arxiv.org/pdf/2301.03704), `pipeline/horizon_reach.py:35–60,63–90`. **NOT TESTED:** this selection could reduce available phase or wrongly exclude a useful bright small secondary.

**Decision:** after coverage, prioritize high inferred sensitivity over raw Tmag or a 500-host quota. **Gain:** if replacement of 200 candidates raises recovery .35→.50 without changing window .60 and confirmation .40, **+0.144**. **Cost:** 5–8 h build/calibrate and 30 provenance checks. **Cheapest kill:** across 20 bright allowed design systems with trusted radii, match W1, compare the predeclared top/bottom half on unchanged 1–3k ppm plants rescaled to apparent flux; kill if the rank adds <10 percentage points of recovery or loses usable window enough to wash out the gain.

## 13. Use binary-specific stability instead of treating 5.6–8 as nature

**Why chosen.** Our published-control pair TIC 172900988 b is already outside the 5.6–8 ratio screen; broadening indiscriminately costs trials and penalizes targets. We need a ranked alternative, not a new universal cutoff.

**CONFIRMED, calculation under the published fit.** [Holman & Wiegert 1999, Eq. 3 and Table 7](https://arxiv.org/pdf/astro-ph/9809315) use acrit/abin ≈ 1.60 + 5.10e − 2.22e² + 4.12μ − 4.27eμ − 5.09μ² + 4.61e²μ² within their simulated domain. For μ=.4, e=.05, it gives acrit/abin≈2.60, Pcrit/Pbin≈4.20; at e=.50 it gives ≈3.76 and ≈7.29. These are stability guides in that model, not formation priors or guarantees. Use a predeclared mixture: narrow 5.6–8 for T183 comparability, plus separate support just beyond the system-specific boundary and a tail through 15; integrate inclination, eccentricity and model uncertainty with clear population weights. **CONFIRMED metadata application:** 36/40 grade-A systems have two masses and e within the fit's chosen .1≤μ≤.5, 0≤e≤.7 domain. Nominal median critical period ratio 5.22, range 2.80–8.34; **16/36** above 5.6, **1/36** above 8 (TIC 464570167, e=.695), **12/36** below 4. Do not extrapolate missing four. Neither stability extreme is a predictor of where planets prefer to form. Protect long-period giants as a distinct discovery channel rather than treating them as noise priors.

**Decision:** use revised stability for target ranking and pair priors only after verification; do not retroactively move T183’s grid. **Gain:** if a tail holds 20% of eligible planets and method raises their combined sensitivity .10→.35, **+0.20** from the common cohort. **Cost:** 3–5 h catalogue/physics work, a day for synthetic coverage checks. **Cheapest kill:** compare ranking at e=0, .25, .5 with published positives and 40 allowed systems. Reject if added periods raise null trials faster than exposure, or if the gain vanishes when high-e binaries/uncertain solutions are omitted.

## 14. Link transits across conjunctions using a displacement window, not fixed period folding

**Why chosen.** Task 6 is two crossings around *one* conjunction. This is a different gain: a subthreshold isolated dip across one binary component can pair with another season when the binary-star position and chord are different.

**LIKELY physics / NOT TESTED pipeline.** At each trial P, use predicted barycentre conjunctions c_k and allow bounded offsets approximated by t_k−c_k ≃ x_star(t_k)/v_planet,x (sign consistently defined). On a circular, edge-on, 2 M☉ system, Pbin=10 d and Pp=70 d give abin≈0.1145 AU, aplanet≈0.419 AU, v≈65 km/s; equal-mass stellar excursions can shift ~1.5 d, much larger than an 8 h transit. Each path pays for trial P/orientation and forbids multiple events on a single orbit except the Task 6 submodel. A common planet radius must fit diluted depths and durations; do not award evidence for an uncovered predicted event. Use dynamic programming or sparse search over event windows, then phase-preserving nulls. [Carter & Agol, QATS](https://arxiv.org/pdf/1210.5136) provides the quasi-periodic search framework; [Windemuth et al. §§2–4, QATS-EB](https://arxiv.org/pdf/1909.07443) explicitly regularizes Δχ² for known binary motions before stacking and tests Kepler systems. It is a precedent, not TESS calibration; [Kostov et al. two-crossing model](https://arxiv.org/pdf/2008.02756) supplies the moving-star geometry.

**Decision:** build a linking trial after the single-sector pair queue and coverage scoreboard. **Gain:** 4 eligible × .40 (≥2 usable conjunctions) × .25 (new coherent recovery in that subset) × .50 (confirm) = **+0.20**. **Cost:** 12–20 h for a sparse prototype, not a global photodynamical search. **Cheapest kill:** on 24 allowed design hosts use artificial two-season events whose matched scores are 4–6, pair them with binary-phase-preserving controls, and require ≥20 points of incremental recovery *within the recoverable-two-window class* at fixed cluster-level alarms. Stop if comparable to a simpler single-score triage.

## 15. Rescue real dips during or near eclipses without opening the full mask

**Why chosen.** Some real transits coincide with the steepest binary gradient, where generic detrending and inverted light fail most badly. A blanket veto discards them, and blanket unmasking floods the shortlist. The promising case is conditional evidence across a second event or across a high-S/N binary template.

**CONFIRMED mechanism / NOT TESTED rescue.** In a joint local fit use (instrument baseline) × (binary flux model − exposure-integrated planet decrement on the visible chord). Partial overlap geometry can change the observable decrement, so do not just add a full-amplitude negative box to an eclipse. Use repeated eclipses from *other* cycles as a leave-one-cycle-out template; allow profile drift and predeclare the timing-jitter range. For a simple white toy, eclipse slope of 4,000 ppm/h times 8 minutes of ephemeris error yields ~530 ppm coherent residual, already half a 1,000 ppm transit; uncertainty belongs in the likelihood. Alert only if sign and timestamp agree with a separately localized off-eclipse event, or repeated residual survives an audited independent sector/template. See [Orosz photodynamical model](https://arxiv.org/pdf/1904.07255), [Kostov discovery modelling](https://arxiv.org/pdf/2105.08614), and Task 7.

**Decision:** never switch the global mask off on the strength of reference P; test a separate near-mask lane. **Gain:** 4 × .35 (overlap class) × .55 (usable) × .30 (incremental recovery) × .35 (confirm) = **+0.081**, not additive with pair uplift. **Cost:** ~8–16 h gated template test. **Cheapest kill:** 20 simulated eclipse residual controls plus 20 allowed design epochs; if jittered eclipse-only templates yield as many high-scoring events as plants at the same workload, abandon except when a second real crossing independently points there.

## 16. Let an alternate product veto only a dip it could have seen

**Why chosen.** Task 8 compares products; this changes the *logic* of independent evidence. T109 already documents that a very noisy copy can vote against a previously measured transit.

**CONFIRMED mechanism; LIKELY leverage.** Let a primary product's time/duration be locked before trying the secondary. Predict expected secondary depth after its own dilution, mask and exposure integration, with uncertainty. If its error is σ and predicted depth d, use d²/σ² as a rough expected information scale before interpreting a result; a 1σ null is not evidence comparable to a null against a predicted 6σ event. A non-detection at predicted S/N 1.5 gives only ~1.1 in Δlog L even assuming independent Gaussian noise; at expected 6 it gives ~18. In reality use joint covariance for shared pixels and stellar noise, so do not naively add significance. Categorize corroborates / genuinely contradicts / uninformative / shares artifacts. T109: `research/stage3/T109-known-planets-2026-11-14.md:24–44`. Calibrate both signs in relevant noise/product classes.

**Decision:** prioritise the three-state check over blanket product replacement. **Gain:** 4 × .60 × .35 (base detectability) × .25 (lost in this veto class) × .50 (salvaged) × .40 = **+0.042**; the known T109 pair motivates this but does not estimate 25%. **Cost:** ~3–6 h saved-event and local-noise prototype, then timed queue. **Cheapest kill:** on saved T109 plus 30 allowed design positives and paired background, stop if suppressing *uninformative* vetoes does not restore true pairs or exceeds the same reviewer-hour threshold. Do not infer significance from “two products” without residual covariance.

## 17. Build a detector-position placebo, not only upside-down light

**Why chosen.** The largest likely search lever is lowering the review barrier *at the same real false-alert workload*. Sign-flipping does not reproduce dips from temperature ramps, scattered-light subtraction, or other binaries' true eclipse residuals.

**CONFIRMED evidence of a gap / NOT TESTED remedy.** R1 had excess real vs inverted even in the design reference; later tests did not support a simple eclipse-edge cause. `research/stage3/MORNING-REPORT-2026-11-11.md:14–35`, `research/stage3/t129/T129-RESULT-2026-11-14.md:3–18`. For an allowed target, retain time-aligned neighbouring design apertures on same camera/CCD, known momentum/downlink intervals, and matched-period EBs on distant CCDs. Maintain star-level folds; use time-shifted controls that keep local gap structure and independent binary phases; blind the reviewer to which arm. Compute local coincident-event density and magnitude/duration match against common-mode artifacts. Preserve independent blind candidate outliers; a simultaneous signal in neighbours can be sky contamination, not proof of instrument noise. Verified synthetic example: for 5 field controls with one independent bad coincidence probability 0.05 each, false blanket veto is 1−.95⁵=22.6%; coincidence alone is too weak, and correlated pointing makes independence optimistic.

**Decision:** develop a calibrated veto/triage aid only if it recovers reviewer time while preserving planted events, never reveal or retune on sealed dips. **Gain:** if it frees enough workload to vet 100 extra qualified hosts at .10×.20×.55×.45×.35, **+0.173** expected via more throughput, not via improving optical precision. **Cost:** 6–10 h for saved-event matched controls and timers. **Cheapest kill:** timed blind A/B on two permitted cameras, 30 negatives and 20 plants; require ≥25% reviewer time saved, with no additional confirmed planted false vetoes in that small test. Keep as diagnostic if transfers fail.

## 18. Make an “outside TESS” discovery multiplier without booking anything

**Why chosen.** A target that can never be independently confirmed can absorb huge review effort. This isn't Task 10's checklist after discovery; it is a pre-search portfolio decision using existing survey records.

**NOT TESTED.** For each high-priority new host, add an *archive-only confirmation opportunity* score: public sector availability in later epochs, public archival Kepler/K2 or CHEOPS coverage where it genuinely overlaps a model window, and public spectroscopic availability sufficient to estimate both components (not just one systemic velocity). Do not treat sparse ASAS-SN/ZTF points as shallow-transit sensitivity; they can validate binary ephemeris only after their cadence/depth is audited. Rank by an expected posterior entropy drop, or cheaper, by expected number of independently adjudicable hypothetical events per reviewer hour. As a decision rule require one independent falsifier for an ambiguous single dip that fits a predeclared budget; otherwise retain it in the queue without follow-up work. [MAST missions](https://archive.stsci.edu/), [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/), [TESS GI programme](https://heasarc.gsfc.nasa.gov/docs/tess/gi-program.html); see Task 10 for no contact constraint.

**Decision:** choose confirmation-rich targets over equally exposed targets with no independent checks, not assume confirmation possible. **Gain:** 4 × .60 (window) × .45 (recover) × .20 (increase in adjudication probability) = **+0.216**. **Cost:** 3–5 h metadata for top 40; requests/instrument access are outside this audit. **Cheapest kill:** archive-only check 20 candidates blind to rank; if almost all apparent independent observations are duplicates or miss the window, drop it from rank and keep a provenance field.

## 19. Measure bias using actual binary populations before spending on short-period stars

**Why chosen.** Task 1's biggest swing is an almost unmeasured short-binary occurrence assumption. Better fitting such binaries is low-value if the relevant planets are rare; conversely ignoring them could be costly. We can bound the business decision without opening their real planet light.

**CONFIRMED literature dependence / NOT TESTED model transfer.** Armstrong's coplanar size cell and Oddo's M-dwarf population have different host and planet ranges and follow-up; treat as different likelihoods, not pooled rates. [Armstrong et al. Tables 5–6](https://arxiv.org/pdf/1404.5617), [Li et al. §5](https://arxiv.org/pdf/1608.01768), [Oddo et al. §§5–6](https://arxiv.org/pdf/2610.22625). Useful break-even calculation: if a bright short lane costs 30 h/500 targets and q=0.04 confirmed per qualifying planetary system, vs new long lane 50 h/500 and q=0.06 with η=0.10, the short lane needs η_short>0.09: 500·η_short·.04/30 > 500·.10·.06/50. At η_short=.01 the same 500 short targets deliver **0.20** expected over 30 h versus **3.0** in the hypothetical long lane; inputs hypothetical and q includes geometry. Re-estimate both q values on matched designs and compute posterior break-even, not “short is forbidden forever.” The binary rotation/spot and planet stability differences need their own strata.

**Decision:** no broad short-host lane unless its conservative yield per hour beats the measured long lane; permit a small validation pilot under separately signed rules. **Gain:** shifting 30 h from this example short lane to the long one gives **+1.6** expected (1.8 minus .2) under those assumed q and rates, not the audited current field rate. **Cost:** <4 h metadata and literature calibration plus shared injections already used for other items. **Cheapest kill:** if plausible rates all lie on one side after q uncertainty, stop collecting more model knobs; if not, run the minimum comparative exercise rather than full short search.

## 20. Adopt sequential hard stops and report a probability of at least one

**Why chosen.** Ahmed wants a real discovery, but a portfolio where all gains require the same season, binaries and assumptions can fail together. Report both the average and the chance of at least one, together with a stop rule. This is the decision system, not another filter.

**CONFIRMED arithmetic / NOT TESTED on project work.** For independent rare confirmed discoveries λ=.25,.50,1.0 imply P(≥1)≈22%,39%,63%; 80% requires λ≈1.61. Shared uncertainty in incidence/recovery reduces the value of substituting an upper-tail mean: a 50/50 mixture of λ=.1 and 1.9 has mean 1 but P(≥1)=47%, not 63%. Put independent readiness, detector, and verification assumptions in a joint scenario table, and pay down the assumption that flips the choice (user-hours, not GPU speed). Run at most two tranches: first design/control fixtures with fixed alarm budget, then a fully approved search of nonfenced validated new hosts. Stop or revert if gains only exist after retrospective thresholds, mismatch P guardrail, or review time doubles. This protects the dream without treating arbitrary P or a one-week null as a verdict.

**Decision:** authorize progress by measured gates; default to the next winning small experiment, not auto-searching 500. **Gain:** not additive; example that avoids committing 20 h at .003/h and redirects them to .010/h gains **+0.14** expected if both measured rates transfer; otherwise unknown. **Cost:** ~2 h to lock the sheet plus timed tests shared with Tasks 6, 11, 12, 17. **Cheapest kill:** re-evaluate allocation under a low population and bad-review-cost scenario; if the winner changes and the proposed pilot cannot adjudicate it, do not commit the larger tranche.

## Reading, caveats and reproducibility

**CONFIRMED evidence used.** The paper checks used full primary texts and relevant figure/table/method sections, not abstract-only searches. This does not claim independent reproduction of every model fit or appendix equation.

- **Yield and catalogs:** Kostov 2020 §§1–6/Tables 1–2 (full article), Martin 2017 transitability equations and finite-mission simulations, Armstrong §§4–6/Tables 5–6 and their selection/occurrence model, Davies §§3,5–8 and Oddo §§2–6. Read the classification/selection and results sections and machine-readable release descriptions for Prša/Kostov TTC, IJspeert §§2–4 including duplicates/manual filters, CALNet methods/limitations, the 2026 spectroscopic catalogue's methods and released rows, and Oddo M&M §§2–4 and the three machine-readable tables. Published occurrence cells and the chosen short-host prior are intentionally not fused.
- **Orbits and published detections:** used Wang & Liu modeling and Tables 1/3; all discovery-model sources in Task 3 at their orbital solution and transit tables, checked reference epochs, observer conventions and historical times where possible. Kostov 2020 and 2021 discovery §§2–7, Davies §§2–6 and Oddo §§2–6 for product/detrending/vetting. Did not run a new photodynamical fit to real light, obtain joint samples for most systems, or validate any future clock against actual cadences.
- **Independent search/photometry/vetting:** literature includes Borkovits/Thornton/Mitnyan/Goldberg timing methods and candidate tables; Caldwell, Feinstein, Han & Brandt, QLP Release Note 004 and Davies on extraction and tests (details in Task 8); Standing and Sairam fit scope rather than transferred performance. Extra hypotheses use Holman & Wiegert's circumbinary fit, Carter & Agol's QATS basic algorithm and Windemuth's binary correction sections/figures. Candidate statistics and programme availability rely on dated mission/catalogue pages and may change.
- **Limits:** no certified detached+usable+validated-clock count for the B list; raw data from Gaia's EB table do not supply the on-target TIC positions/confirmation. The full all-sky Tmag<13 deficit cannot be identified without an observation and EB-omission model. Initial observer-angle readings failed historical cross-checks in two systems and were corrected and retested against published events. No unsupported late-time posterior supplied. No new search run, detections, recovery-rate measurements, or false-alarm calibration. These are the stop signs to respect, not tasks to mark done by moving a threshold after looking.

## Appendix: the actual Task 2 catalogue roster

The main list freezes the 500 highest proxy discovery-coverage ranks after catalogue/alias quarantine. Grade A = formally detached in public spectroscopy; grade B = provisional repeated-year metadata. `observed_sectors_proxy` are released-calendar geometry only, not an inspected photometry inventory; they are not evidence of valid points. `tic_contamination_ratio` and `clock_residual_phase` are present only where appropriate; blank is unknown. The grade-A-only sublist below is not a second count of hosts; 14 are in the top-500 table, 26 additional qualifying A systems rank below it by phase. The queue is not a request to search all or to alter the approved T183 draws.

### 500 coverage-ranked validation leads

```csv
rank,grade,tic,tmag,binary_period_d,sector_count_proxy,W1,W2,rank_score,tic_contamination_ratio,clock_residual_phase,source_tags,observed_sectors_proxy
1,B,233738458,6.30888,14.36538,38,1.00000,1.00000,1.00000,0.02037,0.00326,"CALNet,IJs","14,15,16,17,18,20,21,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,57,58,59,73,74,75,76,77,78,79,80,81,82,84,85,86"
2,A,230128667,8.40838,9.97413,40,1.00000,1.00000,1.00000,,,"Spec,IJs","14,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,83,84,85,86"
3,B,21189379,9.27090,7.59056,21,1.00000,1.00000,1.00000,0.00501,0.00409,IJs,"14,15,18,25,26,41,48,52,53,54,55,58,59,74,75,79,80,81,82,85,86"
4,B,230070983,9.73180,7.35203,43,1.00000,1.00000,1.00000,0.00117,0.00177,"CALNet,IJs","14,15,16,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
5,B,394129213,9.90100,15.61832,42,1.00000,1.00000,1.00000,0.00547,0.00037,IJs,"14,15,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
6,B,55452495,9.95240,17.70742,44,1.00000,1.00000,1.00000,0.02565,0.00017,"CALNet,IJs","1,2,3,4,5,7,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,36,37,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
7,B,167651110,10.17000,7.00142,44,1.00000,1.00000,1.00000,0.00488,0.00094,IJs,"1,2,3,4,5,6,7,9,10,11,12,13,27,28,29,30,31,32,33,34,35,36,37,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
8,B,349268487,10.18640,11.08375,41,1.00000,1.00000,1.00000,12.37713,0.00444,IJs,"1,2,3,4,5,6,7,8,9,10,11,12,13,27,28,30,31,32,33,34,35,36,37,38,39,61,62,63,64,65,67,68,69,87,88,89,90,94,95,96,97"
9,B,358290150,10.21650,8.04494,30,1.00000,1.00000,1.00000,0.00413,0.01153,"CALNet,IJs","2,3,4,5,8,9,12,28,29,30,31,32,35,36,38,39,62,63,64,65,66,68,69,89,90,93,95,96,97,98"
10,B,468601724,10.26920,7.15884,11,1.00000,1.00000,1.00000,0.11770,0.00011,IJs,"18,19,24,25,52,58,59,78,79,85,86"
11,B,356894748,10.28550,8.37864,40,1.00000,1.00000,1.00000,0.03135,0.00048,IJs,"14,15,16,17,18,19,20,21,22,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,58,59,60,73,74,75,76,77,78,79,80,81,82,83,85,86"
12,B,233625771,10.38580,13.28330,41,1.00000,1.00000,1.00000,0.01272,0.00540,"CALNet,IJs","14,16,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85"
13,B,150299840,10.42230,19.47171,43,1.00000,1.00000,1.00000,0.02298,0.00018,IJs,"1,2,3,4,5,6,7,8,9,10,11,12,13,28,29,30,31,32,33,34,35,36,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
14,B,441718074,10.48860,10.45431,39,1.00000,1.00000,1.00000,0.03652,0.00058,IJs,"14,16,18,19,20,21,22,23,24,25,26,40,41,48,49,50,51,52,53,54,55,56,57,58,59,60,73,75,76,77,78,79,80,81,82,83,84,85,86"
15,B,256746539,10.49680,7.21696,29,1.00000,1.00000,1.00000,0.02975,0.00721,IJs,"14,15,16,17,18,21,24,25,41,48,51,52,54,55,56,57,58,59,60,74,75,76,77,78,82,83,84,85,86"
16,B,294269733,10.57800,9.71409,22,1.00000,1.00000,1.00000,0.11201,0.00303,IJs,"3,6,7,8,9,13,30,33,34,35,36,61,62,63,67,69,87,88,89,90,94,96"
17,B,229617878,10.68900,9.84524,42,1.00000,1.00000,1.00000,,0.00591,IJs,"14,15,16,17,18,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
18,B,279979547,10.86460,8.42974,42,1.00000,1.00000,1.00000,0.04147,0.00142,"CALNet,IJs","14,15,16,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
19,B,229404545,10.86560,13.65442,37,1.00000,1.00000,1.00000,0.01856,0.00084,IJs,"14,15,16,17,18,19,20,21,22,23,25,26,40,41,47,48,50,51,52,53,54,55,56,57,58,59,60,74,75,77,79,80,81,82,84,85,86"
20,B,230130556,10.89720,22.25860,38,1.00000,1.00000,1.00000,0.04983,0.00002,"CALNet,IJs","15,16,17,19,20,21,22,23,24,25,26,40,41,47,49,50,51,52,53,54,56,57,58,59,60,73,74,76,77,78,79,80,81,82,83,84,85,86"
21,B,288525633,10.89890,13.05065,36,1.00000,1.00000,1.00000,0.05570,0.00006,IJs,"14,15,17,18,19,20,21,22,23,24,25,26,40,41,47,48,50,51,52,53,54,55,57,58,59,60,74,77,78,79,80,81,82,84,85,86"
22,B,410448693,10.94560,10.78214,29,1.00000,1.00000,1.00000,0.12220,0.01260,"CALNet,IJs","1,4,7,8,10,11,27,28,30,31,34,35,36,37,38,61,62,63,64,67,68,69,87,88,89,90,95,96,97"
23,B,372911013,10.99480,8.18409,28,1.00000,1.00000,1.00000,0.07250,0.00620,IJs,"1,4,5,7,8,9,10,11,27,28,31,34,35,36,37,38,61,62,63,64,68,69,87,88,89,90,95,96"
24,B,229911653,11.01170,7.30881,41,1.00000,1.00000,1.00000,0.07053,0.00118,IJs,"14,15,16,17,18,19,20,21,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,75,76,77,78,79,80,81,82,83,84,85,86"
25,B,287872519,11.03510,8.24547,18,1.00000,1.00000,1.00000,0.98361,0.00123,IJs,"3,6,10,11,12,13,30,33,37,38,39,63,64,65,66,87,90,93"
26,B,398335542,11.05340,8.73054,18,1.00000,1.00000,1.00000,0.02985,0.00136,IJs,"18,19,20,25,26,40,47,52,53,58,59,60,73,74,78,79,85,86"
27,B,233071100,11.19070,12.29704,41,1.00000,1.00000,1.00000,0.04525,0.00191,IJs,"14,15,16,17,18,19,20,21,22,23,24,25,40,41,47,48,49,50,51,52,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
28,B,406926040,11.29240,11.69978,31,1.00000,1.00000,1.00000,0.07799,0.00304,"CALNet,IJs","14,15,16,19,20,22,23,26,40,41,47,49,50,53,54,55,56,57,59,60,73,74,75,76,77,80,81,82,83,84,86"
29,B,233738966,11.33690,9.27073,38,1.00000,1.00000,1.00000,0.04030,0.00128,"CALNet,IJs","14,15,16,17,18,20,21,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,57,58,59,73,74,75,76,77,78,79,80,81,82,84,85,86"
30,B,255920821,11.39420,8.72599,23,1.00000,1.00000,1.00000,0.01321,0.00195,IJs,"16,17,18,19,22,24,25,26,49,52,56,57,58,59,73,76,77,78,79,83,84,85,86"
31,B,277100604,11.42970,7.02515,34,1.00000,1.00000,1.00000,,0.02446,"CALNet,IJs","1,3,4,5,6,7,8,10,11,13,27,28,30,31,33,34,35,36,37,38,61,62,65,66,67,69,87,88,89,93,94,95,96,97"
32,B,349190606,11.42980,9.52536,43,1.00000,1.00000,1.00000,0.05726,0.00100,IJs,"1,2,3,4,6,7,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,36,37,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,97,98"
33,B,219115252,11.49160,8.27076,35,1.00000,1.00000,1.00000,0.03386,0.00021,IJs,"14,15,16,17,19,20,21,22,23,24,26,40,41,47,49,50,51,53,54,56,57,58,59,74,75,76,77,79,80,81,82,83,84,85,86"
34,B,348842168,11.49300,13.91472,44,1.00000,1.00000,1.00000,0.32303,0.00836,"CALNet,IJs","1,2,3,4,5,6,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,36,37,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
35,B,232641326,11.58160,17.86839,43,1.00000,1.00000,1.00000,0.03170,0.00008,"CALNet,IJs","14,15,16,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
36,B,264218779,11.59060,15.07587,43,1.00000,1.00000,1.00000,0.04738,0.00042,IJs,"14,15,16,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
37,B,176874062,11.64480,8.72956,44,1.00000,1.00000,1.00000,0.00729,0.00263,"CALNet,IJs","1,2,3,4,6,7,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,36,37,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
38,B,425069715,11.72790,8.59786,42,1.00000,1.00000,1.00000,,0.01482,IJs,"2,3,4,5,6,7,8,9,10,12,13,27,28,29,30,32,33,34,35,36,37,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
39,B,238197638,11.78740,7.27680,36,1.00000,1.00000,1.00000,0.01447,0.00417,"CALNet,IJs","2,3,5,6,9,10,12,13,27,28,29,30,32,33,36,37,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
40,B,27080721,11.78890,7.62548,13,1.00000,1.00000,1.00000,0.10897,0.00430,IJs,"14,15,40,41,54,55,56,74,75,76,81,82,83"
41,B,149971575,11.82570,9.26434,41,1.00000,1.00000,1.00000,0.04214,0.00001,IJs,"1,2,3,4,5,7,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,37,38,39,61,62,63,64,65,66,67,68,87,88,89,90,93,94,95,97,98"
42,B,363966601,11.89000,7.13569,13,1.00000,1.00000,1.00000,0.18750,0.00235,IJs,"6,7,8,9,33,34,35,36,61,62,87,88,89"
43,B,270953992,10.50610,7.61527,10,1.00000,0.99990,0.99993,0.11724,0.01528,IJs,"14,15,40,41,54,55,74,75,81,82"
44,B,238227405,8.80470,18.60829,37,1.00000,0.99986,0.99990,0.00227,0.00023,"CALNet,IJs","1,2,3,5,6,9,10,12,13,27,28,29,30,32,33,35,36,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
45,B,293480909,11.46510,7.56951,12,1.00000,0.99969,0.99979,0.77397,0.00110,IJs,"1,12,13,27,28,39,66,67,68,93,94,95"
46,B,154874104,9.39770,7.15197,12,1.00000,0.99957,0.99970,0.00514,0.00112,IJs,"19,20,25,26,40,47,52,53,73,74,79,86"
47,B,421308357,10.36400,16.68232,35,1.00000,0.99923,0.99946,0.01880,0.00104,"CALNet,IJs","14,15,16,17,19,20,22,23,24,26,40,41,47,49,50,53,54,55,56,57,58,59,60,73,74,76,77,79,80,81,82,83,84,85,86"
48,B,236771723,11.39360,26.35216,40,1.00000,0.99923,0.99946,0.00337,0.00081,"CALNet,IJs","14,15,16,17,18,19,20,21,23,24,25,26,40,41,47,48,49,50,51,53,54,55,56,57,58,59,60,73,74,75,76,77,78,80,81,82,83,84,85,86"
49,B,340061937,11.51180,7.86101,13,1.00000,0.99915,0.99940,0.06582,0.00796,IJs,"7,8,9,33,34,35,36,61,62,63,87,88,89"
50,B,235944502,10.05330,9.33542,18,1.00000,0.99882,0.99917,0.09174,0.00025,IJs,"18,20,24,25,26,40,47,52,53,58,59,60,73,74,78,79,85,86"
51,B,372913430,8.35020,13.47797,22,0.99998,0.99868,0.99907,0.23263,0.00065,"CALNet,IJs","1,4,7,8,9,10,11,27,31,34,35,36,37,61,62,63,64,68,88,89,90,95"
52,B,287196843,11.88280,16.11795,31,1.00000,0.99845,0.99892,0.01768,0.00048,IJs,"14,16,17,20,23,24,26,40,41,47,50,53,54,55,56,57,58,59,60,73,74,75,76,77,80,81,82,83,84,85,86"
53,B,307291318,5.42960,14.15986,29,1.00000,0.99813,0.99869,,0.00373,"CALNet,IJs","2,3,5,6,9,10,11,12,13,29,32,33,35,36,37,38,39,62,63,64,65,66,69,87,89,90,93,96,98"
54,B,391923287,11.68750,19.27820,43,0.99992,0.99805,0.99861,0.01915,0.01273,IJs,"1,2,3,4,5,6,7,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,36,37,38,39,61,62,63,64,66,67,68,69,87,88,89,90,93,94,95,97,98"
55,B,410450228,10.68450,15.77840,24,1.00000,0.99788,0.99852,0.01286,0.00017,"CALNet,IJs","1,4,7,8,9,10,11,27,31,34,35,36,37,61,62,63,64,68,87,88,89,90,95,97"
56,B,429409242,11.12120,7.20357,10,1.00000,0.99780,0.99846,,0.00456,IJs,"15,16,55,56,57,75,76,77,82,84"
57,B,268839084,6.46630,7.63136,9,1.00000,0.99640,0.99748,,0.02094,"CALNet,IJs","14,15,41,54,55,74,75,81,82"
58,B,122496878,11.33560,7.41780,10,1.00000,0.99455,0.99618,0.17586,0.00208,IJs,"8,9,10,35,36,37,62,63,89,90"
59,B,365106794,11.30190,7.96463,12,1.00000,0.99341,0.99539,0.36202,0.01559,IJs,"14,15,16,55,56,57,75,76,77,82,83,84"
60,B,154872375,9.02855,8.02865,12,0.99951,0.99264,0.99470,0.01288,0.01246,"CALNet,IJs","14,19,20,21,26,40,47,53,59,74,79,86"
61,B,120689895,10.78480,7.40476,9,1.00000,0.99235,0.99465,1.07609,0.00321,IJs,"14,26,40,41,53,54,74,80,81"
62,B,106604879,9.44490,7.53467,9,1.00000,0.99176,0.99423,0.11705,0.00219,IJs,"7,33,34,61,87,88,108,109,110"
63,B,45302215,11.91940,8.19962,10,0.99839,0.99172,0.99372,0.33308,0.01554,IJs,"8,9,10,35,36,37,62,63,89,90"
64,B,118550012,10.89610,8.30982,10,0.99941,0.99125,0.99370,0.22635,0.01861,IJs,"8,9,10,35,36,37,62,63,89,90"
65,B,307215323,10.50750,15.00974,26,0.99908,0.99115,0.99353,1.41494,0.02214,IJs,"2,5,6,9,10,11,12,29,32,33,35,36,37,38,39,62,63,65,66,69,87,89,90,93,96,98"
66,B,256622972,11.68650,11.62798,21,0.99943,0.99056,0.99322,0.48719,0.00035,IJs,"14,15,16,17,21,24,41,51,54,55,56,57,58,74,75,77,78,81,82,84,85"
67,B,277236190,10.83370,7.16273,9,1.00000,0.98966,0.99277,0.32538,0.00719,IJs,"14,16,41,55,56,75,76,82,83"
68,B,160190847,11.87650,8.95490,13,1.00000,0.98842,0.99190,0.92748,0.00950,IJs,"19,20,25,40,47,52,53,59,60,73,74,79,86"
69,B,303246826,11.08880,11.60640,13,0.99967,0.98802,0.99151,0.44514,0.00924,IJs,"14,15,16,41,54,55,56,74,75,76,81,82,83"
70,B,336337139,7.95243,7.80222,10,0.99902,0.98769,0.99109,,0.00152,IJs,"15,17,55,56,57,76,77,82,83,84"
71,B,40377020,10.40500,7.67881,9,1.00000,0.98594,0.99016,0.14108,0.02295,IJs,"14,15,41,54,55,74,75,81,82"
72,B,89614511,6.53520,8.28299,10,1.00000,0.98560,0.98992,,0.00116,"CALNet,IJs","8,9,35,36,61,62,63,88,89,90"
73,B,233829984,8.88164,12.94895,14,0.99870,0.98523,0.98927,0.00721,0.00135,"CALNet,IJs","14,15,16,17,41,55,56,57,75,76,77,82,83,84"
74,B,122416299,11.63510,7.51738,8,0.99729,0.98484,0.98858,0.25877,0.01918,IJs,"8,10,35,36,62,63,89,90"
75,B,150136763,11.91320,7.06702,8,0.99947,0.98322,0.98809,0.67086,0.02421,IJs,"7,8,34,61,88,108,109,110"
76,B,156907585,11.47220,7.92659,9,1.00000,0.98210,0.98747,0.11065,0.02074,IJs,"6,7,33,34,61,87,88,108,109"
77,B,312083267,8.38189,7.87818,8,0.99941,0.98218,0.98735,0.09625,0.00274,"CALNet,IJs","14,15,41,54,55,75,81,82"
78,B,40365873,11.07500,8.36149,9,0.99670,0.98263,0.98685,0.54566,0.00408,IJs,"14,15,41,54,55,74,75,81,82"
79,B,158273850,11.14950,8.30377,11,0.99943,0.98090,0.98646,0.14346,0.00090,IJs,"14,26,40,41,53,54,55,74,75,80,82"
80,B,43195856,9.70220,7.76414,8,0.99967,0.98033,0.98613,0.17876,0.00067,IJs,"14,15,41,54,55,75,81,82"
81,B,146261607,10.17490,8.49181,9,1.00000,0.98000,0.98600,0.08869,0.00378,IJs,"7,8,34,35,61,62,88,109,110"
82,B,186139518,11.17820,9.13767,10,0.99949,0.97906,0.98519,0.12108,0.02077,IJs,"14,15,41,55,56,75,76,81,82,83"
83,B,272841744,9.60510,9.09151,10,1.00000,0.97732,0.98412,0.15775,0.01862,IJs,"14,15,41,54,55,56,74,75,81,82"
84,B,239294045,10.50400,8.17877,9,0.99835,0.97656,0.98310,0.24638,0.00123,IJs,"14,15,41,54,55,74,75,81,82"
85,B,272273436,11.37330,8.50875,9,0.99463,0.97774,0.98281,0.14145,0.00220,IJs,"14,15,41,54,55,74,75,81,82"
86,B,167759820,11.55870,7.34510,7,0.99947,0.97559,0.98275,0.14785,0.00174,IJs,"5,6,32,33,98,107,108"
87,B,401475580,11.47930,8.09867,8,0.99790,0.97618,0.98269,,0.01821,IJs,"8,9,35,36,62,63,89,90"
88,B,438188580,9.39630,7.34699,8,0.99929,0.97414,0.98169,0.02188,0.02124,IJs,"6,33,43,44,45,71,72,87"
89,B,400637694,9.96170,7.17295,9,0.99683,0.97479,0.98140,0.01233,0.01920,IJs,"20,44,45,46,47,60,71,72,1751"
90,B,283779553,11.71650,8.48034,9,1.00000,0.97323,0.98126,0.12022,0.00496,IJs,"8,34,35,61,62,88,89,109,110"
91,B,458029703,10.89290,7.66073,8,0.99257,0.97280,0.97873,0.15084,0.00472,IJs,"9,10,36,37,63,64,90,99"
92,B,437560210,9.69100,8.13952,8,0.99754,0.97028,0.97845,,0.01049,IJs,"9,10,35,36,62,63,89,90"
93,B,4170917,9.95340,7.51463,8,0.99870,0.96967,0.97838,0.13387,0.00286,IJs,"8,9,35,62,89,99,109,110"
94,B,464906993,10.67340,7.51701,7,0.99674,0.97024,0.97819,0.16588,0.01412,IJs,"10,11,37,38,63,64,90"
95,B,148126005,10.92800,8.53660,8,1.00000,0.96879,0.97815,0.05848,0.01551,IJs,"6,7,33,34,87,88,108,109"
96,B,59474839,11.09770,8.15129,9,0.99668,0.96779,0.97646,0.04179,0.00078,IJs,"6,33,43,44,45,71,72,87,1751"
97,B,469125502,10.07080,7.66027,7,0.99158,0.96993,0.97642,,0.00144,IJs,"9,10,36,37,63,64,90"
98,B,465072807,9.08900,7.85831,8,0.99691,0.96712,0.97606,0.06221,0.00456,IJs,"10,11,37,38,63,64,90,99"
99,B,115637849,8.74738,8.45840,9,0.99776,0.96564,0.97527,0.01060,0.02094,IJs,"19,43,44,45,59,71,72,73,1751"
100,B,172257098,9.33808,8.23372,8,0.99581,0.96549,0.97459,0.01176,0.00047,IJs,"6,7,33,87,107,108,109,110"
101,B,372379720,11.85760,9.01638,9,0.99552,0.96505,0.97419,0.36900,0.00183,IJs,"10,11,36,37,38,63,64,65,90"
102,B,289815300,10.83760,9.45450,10,0.99827,0.96250,0.97323,0.08631,0.00072,IJs,"19,25,26,52,53,59,60,73,79,86"
103,B,132088253,9.02110,9.41133,10,0.99636,0.96248,0.97265,0.05281,0.01131,IJs,"7,8,34,35,61,62,88,89,109,110"
104,B,145716777,10.08860,8.46137,8,0.99109,0.96244,0.97104,,0.01303,IJs,"8,9,35,36,62,63,89,90"
105,B,260639999,11.06300,45.34845,43,0.99695,0.95931,0.97060,0.17960,0.00300,"CALNet,IJs","1,2,3,4,5,6,7,8,9,10,11,12,13,28,29,30,31,32,33,34,35,36,38,39,61,62,63,64,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
106,B,115518552,11.37930,7.98962,7,0.99371,0.95951,0.96977,0.31160,0.00629,IJs,"24,25,26,51,52,78,79"
107,B,416707335,10.98810,8.89588,9,0.99632,0.95787,0.96940,0.04470,0.00092,IJs,"14,15,41,55,56,75,76,81,83"
108,B,74712191,11.84220,7.22977,7,0.99662,0.95728,0.96908,0.09946,0.01333,"CALNet,IJs","8,9,35,36,62,89,110"
109,B,140148575,9.40450,8.06257,9,0.99339,0.95848,0.96895,0.01379,0.01975,IJs,"8,9,34,35,36,61,63,88,90"
110,B,137321400,10.46870,7.69677,8,0.99261,0.95805,0.96842,0.11533,0.00098,IJs,"19,25,26,52,53,59,73,86"
111,B,366927709,9.95270,8.78707,8,0.99628,0.95573,0.96789,0.10773,0.01820,IJs,"15,16,55,56,75,76,82,83"
112,B,366927545,11.30570,8.78737,8,0.99634,0.95563,0.96784,0.51208,0.02308,IJs,"15,16,55,56,75,76,82,83"
113,B,287323179,11.21300,17.67655,19,0.99624,0.95485,0.96727,0.41157,0.00353,IJs,"3,6,7,8,9,13,33,34,35,36,61,62,63,67,69,87,88,89,94"
114,B,19495076,8.88860,7.90178,8,1.00000,0.95264,0.96685,0.00349,0.01403,"TTC4,IJs","8,9,35,62,89,99,109,110"
115,B,185773218,10.31270,8.11353,7,0.99280,0.95412,0.96572,0.07839,0.00176,IJs,"14,15,41,54,55,81,82"
116,B,429458843,9.73840,8.11264,8,0.99699,0.95192,0.96544,0.55992,0.02346,IJs,"11,12,38,65,99,100,101,102"
117,B,458114381,9.42570,7.14585,7,0.99312,0.95276,0.96487,2.64755,0.00545,IJs,"10,36,37,63,64,90,99"
118,B,185676310,11.80200,9.31609,9,0.99040,0.95376,0.96475,0.19998,0.01225,IJs,"14,15,41,54,55,56,75,76,81"
119,B,233318540,10.62290,12.92302,12,0.99780,0.94981,0.96421,0.06603,0.01981,IJs,"14,15,54,55,56,57,75,76,81,82,83,84"
120,B,379345644,11.62820,8.33490,8,0.99508,0.95083,0.96410,3.56848,0.00795,IJs,"10,11,37,38,64,99,100,101"
121,B,441560400,11.43930,8.68816,9,0.98875,0.95241,0.96331,0.02773,0.00094,IJs,"19,20,26,40,47,53,60,73,74"
122,B,307681767,10.33920,8.53225,8,0.98842,0.95111,0.96230,0.40211,0.01519,IJs,"10,11,37,38,64,65,99,100"
123,B,295381618,11.04140,7.92094,6,0.98767,0.95133,0.96224,0.30248,0.00244,IJs,"10,11,37,38,64,65"
124,B,64601031,10.76780,8.73659,8,0.99935,0.94486,0.96121,0.13036,0.00945,IJs,"7,33,34,87,88,108,109,110"
125,B,107541542,11.39430,8.49999,8,0.99746,0.94358,0.95975,0.15068,0.00524,IJs,"7,34,61,87,88,108,109,110"
126,B,145760541,10.55300,8.78854,8,0.99965,0.94261,0.95972,,0.01870,IJs,"7,8,34,35,61,88,109,110"
127,B,253302516,10.15570,7.46787,7,0.99613,0.93870,0.95593,0.21486,0.00832,"CALNet,IJs","11,38,64,65,99,100,101"
128,B,368165681,11.58730,9.68639,9,0.99554,0.93850,0.95561,0.14359,0.00243,IJs,"17,18,24,25,52,78,79,85,86"
129,B,341630764,10.78990,10.98185,11,0.99469,0.93744,0.95461,0.47092,0.00013,IJs,"14,20,21,26,40,41,47,53,60,73,74"
130,B,272437780,11.48900,7.65836,7,0.98948,0.93713,0.95284,0.18661,0.00698,IJs,"9,10,36,37,63,90,99"
131,B,379246831,9.05270,11.02327,10,0.99740,0.93241,0.95191,0.00972,0.00317,IJs,"18,19,25,52,58,59,78,79,85,86"
132,B,419095406,10.40090,8.70621,8,0.99129,0.93475,0.95172,0.17564,0.00780,IJs,"7,8,34,61,88,108,109,110"
133,B,159576379,11.86390,9.74999,9,0.99288,0.93335,0.95121,0.12870,0.01731,IJs,"14,40,41,54,55,74,75,81,82"
134,B,351924579,9.81904,7.03145,7,0.99658,0.93170,0.95117,0.04530,0.01727,IJs,"14,16,41,56,75,76,82"
135,B,351924589,9.88980,7.03055,7,0.99658,0.93142,0.95097,0.05982,0.00392,IJs,"14,16,41,56,75,76,82"
136,B,330280388,11.81300,7.42977,7,0.99308,0.93166,0.95009,,0.00666,IJs,"11,38,65,99,100,101,102"
137,B,298014698,10.50690,7.51188,6,0.99518,0.93050,0.94990,0.32516,0.01921,IJs,"14,15,41,55,81,82"
138,B,143591412,10.63280,9.34950,8,0.98435,0.93412,0.94919,0.04973,0.02469,IJs,"7,8,34,35,61,62,88,89"
139,B,307815952,11.99220,9.33862,9,0.99290,0.92765,0.94723,0.06616,0.00442,IJs,"6,33,43,44,45,71,72,87,1751"
140,B,457415016,11.50750,8.63598,7,0.98169,0.93154,0.94658,0.30782,0.00867,IJs,"9,10,36,37,63,64,90"
141,B,304105581,11.09240,9.40390,8,0.98969,0.92611,0.94518,0.28617,0.02247,IJs,"15,16,55,56,75,76,82,83"
142,B,130336370,10.82470,9.54820,8,0.99510,0.92358,0.94504,0.04553,0.00101,IJs,"6,7,8,33,34,61,87,88"
143,B,469132010,11.04670,8.27657,6,0.98588,0.92662,0.94439,0.17877,0.01615,IJs,"9,10,36,37,63,64"
144,B,134419083,11.91300,7.31770,7,0.99176,0.92224,0.94310,0.62639,0.00460,IJs,"9,10,36,63,90,99,110"
145,B,399059758,11.45790,8.29842,6,0.98332,0.92556,0.94289,0.15466,0.00284,IJs,"10,11,37,38,64,65"
146,B,49390558,10.59990,7.23278,6,0.99131,0.91976,0.94123,0.07686,0.01424,IJs,"13,39,66,93,103,104"
147,B,391547076,11.17900,9.85848,8,0.99154,0.91848,0.94040,0.72974,0.00426,IJs,"9,10,35,36,62,63,89,90"
148,B,457739149,9.58200,8.05285,7,0.99129,0.91758,0.93970,0.08244,0.00699,IJs,"10,36,37,63,64,90,99"
149,A,306384700,8.61670,8.19192,8,0.98733,0.91925,0.93967,,,"Spec,IJs","10,11,37,63,64,90,99,100"
150,B,333173055,9.26730,7.04975,7,0.99729,0.91437,0.93925,0.23999,0.00236,IJs,"11,12,38,65,99,100,102"
151,B,64695809,11.30130,10.33847,9,0.99284,0.91427,0.93784,0.30229,0.02308,IJs,"7,33,34,61,87,88,108,109,110"
152,B,371839073,9.18850,7.59177,7,0.99156,0.91398,0.93725,0.00323,0.00183,"Prsa,IJs","13,27,67,94,101,103,104"
153,B,191457397,10.78500,8.47706,7,0.97809,0.91882,0.93660,0.04483,0.01855,IJs,"8,9,35,62,89,109,110"
154,B,91827516,9.76722,9.13443,8,0.99286,0.91119,0.93569,0.22547,0.00708,IJs,"14,15,41,54,55,75,81,82"
155,B,267668801,10.59100,12.60442,11,0.98869,0.91180,0.93487,0.01917,0.02403,IJs,"15,40,41,53,54,55,74,75,80,81,82"
156,B,32818151,11.20570,8.11894,7,0.98653,0.91093,0.93361,0.17127,0.01264,IJs,"9,35,36,62,63,89,99"
157,B,130513129,11.45680,8.30659,7,0.99284,0.90798,0.93344,0.03497,0.01798,IJs,"6,7,8,33,34,61,88"
158,B,230282500,11.22120,11.87877,10,0.99076,0.90623,0.93159,0.01032,0.00748,IJs,"14,26,40,52,53,54,74,79,80,81"
159,A,6926230,9.39340,7.15843,6,0.99146,0.90540,0.93121,,,"Spec,IJs","44,45,46,71,72,1751"
160,B,40621447,11.85500,10.89734,9,0.98871,0.90503,0.93013,1.52260,0.01048,IJs,"14,15,41,54,55,74,75,81,82"
161,B,324675853,11.14900,8.40466,7,0.98484,0.90666,0.93011,2.12651,0.01374,IJs,"10,11,37,38,64,99,100"
162,B,45183330,11.95080,8.44345,7,0.98704,0.90558,0.93002,0.18973,0.00222,IJs,"8,9,10,35,36,63,90"
163,B,299222138,8.58890,12.76587,11,0.99044,0.90302,0.92924,0.00281,0.01799,"CALNet,IJs","15,40,41,53,54,55,74,75,80,81,82"
164,B,396907792,9.54160,7.26074,6,0.99679,0.90025,0.92921,0.04688,0.01509,IJs,"13,39,66,93,103,104"
165,B,210324965,11.11210,8.09206,7,0.99213,0.89876,0.92677,,0.01079,IJs,"11,38,65,99,100,101,102"
166,B,306560429,11.94810,8.52353,7,0.98393,0.90059,0.92559,,0.02078,IJs,"10,11,37,38,64,99,100"
167,B,442662765,11.29630,9.06169,7,0.97902,0.90149,0.92475,,0.00660,IJs,"9,10,36,37,63,64,90"
168,B,170196062,10.96710,11.15019,9,0.99133,0.89535,0.92414,0.45986,0.00918,IJs,"14,15,41,54,55,74,75,81,82"
169,B,102464312,7.92750,7.36427,7,0.99125,0.89512,0.92396,0.00302,0.00005,IJs,"9,10,36,63,90,99,110"
170,B,94816342,11.61590,8.74445,8,0.98163,0.89830,0.92330,0.04069,0.01439,IJs,"20,44,45,46,47,71,72,1751"
171,B,263928803,7.70506,7.35068,5,0.98798,0.89473,0.92271,0.06845,0.00246,"CALNet,IJs","25,26,52,53,79"
172,B,27654905,10.07110,8.58996,8,0.99196,0.89227,0.92218,0.00259,0.00216,IJs,"7,34,44,45,46,71,72,1751"
173,B,231736113,11.42660,10.57040,8,0.99001,0.89221,0.92155,0.04549,0.02125,"CALNet,IJs","4,5,6,31,32,33,87,98"
174,B,139179255,11.65150,7.30127,6,0.98472,0.89419,0.92135,0.46845,0.01428,IJs,"7,34,87,108,109,110"
175,B,95509983,11.36470,8.80891,7,0.98541,0.89343,0.92103,0.16983,0.00671,IJs,"7,33,34,87,108,109,110"
176,B,311919035,9.75500,7.51060,6,0.99304,0.88853,0.91988,0.10080,0.00662,IJs,"19,44,45,71,72,1751"
177,B,465012602,11.93610,8.01627,7,0.98442,0.89199,0.91972,,0.02164,IJs,"10,11,37,63,64,90,99"
178,B,368845853,10.82300,7.12513,6,0.99329,0.88814,0.91969,0.28035,0.02143,IJs,"12,39,66,93,103,104"
179,B,112482903,10.06670,8.49651,7,0.99019,0.88658,0.91766,0.05885,0.00909,IJs,"7,34,61,88,108,109,110"
180,B,233793497,9.21934,16.34898,13,0.98798,0.88747,0.91762,0.00818,0.00432,IJs,"14,15,16,17,41,55,57,75,76,77,82,83,84"
181,A,263931812,11.03000,18.24167,16,0.98875,0.88649,0.91717,,,"CALNet,Spec,IJs","14,15,25,26,40,41,52,53,54,74,75,79,80,81,82,86"
182,B,461777471,10.80960,10.15205,8,0.98037,0.88865,0.91617,,0.01967,IJs,"9,10,35,36,62,63,89,90"
183,B,134114443,10.40630,9.70239,8,0.99131,0.88041,0.91368,0.03188,0.01179,IJs,"7,8,34,35,61,88,109,110"
184,A,160268701,8.63287,11.20719,10,0.99050,0.87876,0.91228,,,"CALNet,Spec","14,20,21,40,41,47,53,60,74,75"
185,B,147774021,11.45140,7.49742,6,0.99316,0.87508,0.91051,0.26584,0.00668,IJs,"7,33,87,108,109,110"
186,B,126526944,11.91910,8.61828,7,0.98706,0.87771,0.91051,0.35567,0.01570,IJs,"7,34,61,88,108,109,110"
187,B,67525659,10.71580,9.33263,7,0.97868,0.88106,0.91035,0.40627,0.01800,IJs,"10,11,37,38,64,100,101"
188,B,409472517,10.34660,10.48257,8,0.98759,0.87583,0.90936,0.03655,0.01171,IJs,"7,33,34,87,88,108,109,110"
189,B,149934680,9.51110,55.48052,42,0.98645,0.87502,0.90845,0.20623,0.00010,IJs,"1,2,3,4,5,7,8,9,10,11,12,13,27,28,29,30,31,32,33,34,35,37,38,39,61,62,63,65,66,67,68,69,87,88,89,90,93,94,95,96,97,98"
190,B,385279674,11.49780,10.00719,8,0.98814,0.87258,0.90725,,0.02053,IJs,"11,12,38,65,99,100,101,102"
191,B,385274997,11.49010,10.00783,8,0.98836,0.87217,0.90703,,0.01400,IJs,"11,12,38,65,99,100,101,102"
192,B,384718194,11.58130,13.44591,10,0.97054,0.87539,0.90393,0.76704,0.00439,IJs,"9,10,35,36,37,62,63,64,89,90"
193,B,157344363,11.73720,9.88402,8,0.97880,0.86975,0.90247,0.02072,0.00219,IJs,"6,7,33,34,61,87,88,109"
194,B,317090832,10.91850,8.68980,7,0.99093,0.86086,0.89988,0.00721,0.00141,"CALNet,IJs","6,32,33,98,107,109,110"
195,B,466037774,10.86490,8.54168,7,0.98183,0.86399,0.89934,,0.01223,IJs,"10,11,37,38,64,90,99"
196,B,231592963,7.89000,7.66657,5,0.98926,0.85964,0.89852,0.19160,0.01669,IJs,"8,34,35,109,110"
197,B,114112315,10.84780,8.85420,7,0.98421,0.86017,0.89738,,0.00923,IJs,"7,34,61,88,108,109,110"
198,B,293618358,10.20890,10.48430,8,0.97074,0.86525,0.89690,0.00356,0.00973,IJs,"1,27,28,67,68,94,95,103"
199,B,139671311,11.51820,7.82506,7,0.98370,0.85767,0.89548,0.40786,0.00278,IJs,"6,33,45,71,72,87,1751"
200,B,154168236,9.65010,8.49955,6,0.98865,0.85518,0.89522,0.10609,0.00249,IJs,"7,8,34,88,109,110"
201,B,35162294,9.97870,7.29584,6,0.99227,0.85276,0.89461,0.01266,0.01506,IJs,"6,7,33,87,108,110"
202,B,355686720,9.42040,13.31063,10,0.98358,0.85608,0.89433,0.00646,0.00245,IJs,"1,2,28,68,95,96,102,103,104,105"
203,B,37793576,11.34450,7.73539,6,0.97620,0.85752,0.89313,0.09216,0.00729,IJs,"6,33,87,107,109,110"
204,B,234505865,11.10950,12.64611,10,0.96511,0.85793,0.89008,0.11901,0.00622,IJs,"1,2,28,29,68,69,95,96,103,104"
205,B,448943956,11.62600,11.43360,9,0.98816,0.84770,0.88984,0.34102,0.01496,IJs,"11,12,38,39,65,99,100,101,102"
206,B,234411056,10.77050,8.59995,7,0.99223,0.84572,0.88967,0.06651,0.00750,IJs,"7,44,45,46,71,72,1751"
207,B,192865493,11.15380,10.29671,8,0.98421,0.84711,0.88824,0.93170,0.00884,IJs,"11,12,38,65,99,100,101,102"
208,B,303089265,10.54050,14.58194,10,0.97955,0.84513,0.88546,0.01350,0.00404,IJs,"9,10,11,36,37,38,63,64,65,90"
209,B,141437239,8.82930,10.99414,8,0.97404,0.84735,0.88536,,0.00982,IJs,"8,9,35,61,62,88,89,110"
210,B,172697469,11.84090,10.00418,7,0.97929,0.84086,0.88239,0.19356,0.01480,IJs,"6,7,33,87,108,109,110"
211,B,31301392,11.47780,9.82946,7,0.98069,0.83917,0.88163,0.42548,0.01224,IJs,"5,6,32,98,107,108,109"
212,B,75206967,10.07530,10.78628,8,0.96897,0.84410,0.88156,0.07139,0.00935,IJs,"8,9,35,36,62,63,89,110"
213,B,17595831,10.91530,9.61615,8,0.96320,0.84204,0.87839,0.03747,0.00769,IJs,"7,34,44,45,46,71,72,1751"
214,B,400963037,7.79150,10.61159,8,0.98362,0.83234,0.87772,,0.01157,IJs,"10,11,37,38,64,99,100,101"
215,B,332626690,11.21110,13.86115,10,0.97361,0.83468,0.87636,0.02071,0.00269,IJs,"25,26,40,52,53,54,74,79,80,81"
216,B,144882339,11.99040,7.04784,5,0.99390,0.82499,0.87566,1.63317,0.01324,IJs,"12,38,65,102,103"
217,B,145717796,10.64150,11.49905,8,0.94967,0.84344,0.87531,0.25694,0.01467,IJs,"8,9,35,36,62,63,89,90"
218,B,169319248,9.32560,7.27874,6,0.97548,0.83016,0.87376,0.00148,0.00560,"CALNet,IJs","5,32,98,107,108,110"
219,B,280388400,10.25150,9.32842,7,0.96606,0.83411,0.87369,,0.01467,IJs,"10,11,37,38,64,99,100"
220,B,155130043,9.83000,9.79943,7,0.97009,0.83120,0.87287,0.08511,0.00150,IJs,"7,8,34,61,88,109,110"
221,B,8444713,10.28160,9.40555,6,0.96562,0.83055,0.87107,0.02377,0.01363,"CALNet,IJs","24,25,51,52,78,79"
222,B,443331894,10.79660,9.44963,6,0.96529,0.83022,0.87074,,0.00971,IJs,"9,10,36,37,63,64"
223,B,393975918,11.46620,10.13085,7,0.96934,0.82424,0.86777,0.20317,0.01883,IJs,"11,12,38,39,65,100,101"
224,B,270452488,10.78060,10.26756,7,0.95744,0.82933,0.86776,0.26941,0.00649,IJs,"25,26,40,52,53,79,80"
225,B,372374518,9.44410,11.51208,8,0.97500,0.81883,0.86568,0.11005,0.00866,IJs,"10,11,37,38,63,64,65,90"
226,B,263768239,10.98990,12.07803,9,0.98328,0.81209,0.86345,0.12952,0.00044,IJs,"12,39,65,66,93,99,100,101,102"
227,B,46691429,11.75040,12.32145,9,0.98256,0.80967,0.86154,1.12672,0.00477,IJs,"12,38,39,65,99,100,101,102,103"
228,B,449866954,10.37160,10.88568,7,0.98641,0.80367,0.85849,0.82328,0.01338,IJs,"11,12,37,38,39,64,65"
229,B,454853284,10.66090,9.43559,6,0.97784,0.80725,0.85843,0.26185,0.00507,IJs,"11,12,38,39,64,65"
230,B,294464383,10.60530,11.01118,9,0.97552,0.80821,0.85840,0.01121,0.00077,IJs,"7,33,44,45,46,71,72,87,1751"
231,B,271266632,11.47920,10.88269,8,0.96136,0.81295,0.85747,0.29482,0.01412,IJs,"34,44,45,61,71,72,88,1751"
232,B,28126316,9.90660,9.79173,7,0.97927,0.80371,0.85638,0.19602,0.01692,IJs,"26,40,53,54,74,80,81"
233,B,324397969,8.63290,11.22397,8,0.95418,0.81409,0.85612,,0.00287,IJs,"10,11,37,38,64,65,99,100"
234,B,191853779,10.53680,10.41923,8,0.96702,0.80697,0.85498,0.19255,0.00720,IJs,"8,9,35,62,89,99,109,110"
235,B,412392291,10.48670,11.71352,8,0.97404,0.80363,0.85475,0.11965,0.01834,IJs,"7,34,61,87,88,108,109,110"
236,B,360782142,10.95670,9.04609,6,0.96958,0.80546,0.85470,0.41676,0.00542,IJs,"9,10,36,37,64,90"
237,A,451596415,9.56420,9.92610,7,0.97589,0.80237,0.85443,,,"CALNet,Spec","13,27,39,66,67,93,94"
238,B,147977348,10.03670,10.00650,7,0.98006,0.79966,0.85378,0.03744,0.00672,"CALNet,IJs","6,7,33,34,87,108,109"
239,B,240118345,11.60750,11.26454,8,0.97841,0.79510,0.85010,0.12784,0.01269,IJs,"20,43,44,45,60,71,72,1751"
240,B,267512513,11.81750,8.91435,6,0.97054,0.79751,0.84942,0.64953,0.00805,IJs,"10,11,37,38,99,100"
241,B,317042573,11.17420,9.76158,7,0.96425,0.79980,0.84914,,0.00371,IJs,"10,11,37,38,64,99,100"
242,B,412014494,9.38710,11.47397,8,0.98075,0.79181,0.84849,0.00395,0.00449,"CALNet,IJs","13,27,67,94,101,102,103,104"
243,B,451828240,11.75400,8.30922,6,0.96792,0.79592,0.84752,,0.02400,IJs,"10,11,37,64,99,100"
244,B,119520478,11.67530,10.76031,7,0.95717,0.79905,0.84649,0.18439,0.00515,IJs,"6,7,33,34,87,108,109"
245,B,132958640,9.53970,9.64014,7,0.95939,0.79590,0.84495,0.09783,0.01609,IJs,"9,10,36,63,89,90,99"
246,B,3130904,11.57970,11.92004,9,0.96112,0.79460,0.84455,0.30797,0.00228,IJs,"8,9,35,36,62,89,99,109,110"
247,B,407259764,9.92550,10.25013,7,0.97123,0.78935,0.84391,0.04580,0.00217,IJs,"14,40,41,54,74,80,81"
248,B,142356990,11.19560,8.46888,6,0.97371,0.78805,0.84375,0.11961,0.00015,IJs,"7,34,61,88,109,110"
249,B,274948663,11.45210,13.83797,10,0.95622,0.79547,0.84370,1.09883,0.00183,IJs,"18,19,24,25,52,58,59,79,85,86"
250,B,185943322,11.97870,10.84982,7,0.95919,0.79075,0.84128,0.42209,0.01307,IJs,"14,15,41,54,55,81,82"
251,B,324835099,11.99420,9.98690,7,0.96602,0.78676,0.84054,,0.01847,IJs,"10,11,37,38,64,99,100"
252,B,121998448,11.22940,10.23780,7,0.97272,0.78288,0.83983,0.23279,0.00966,IJs,"14,40,41,54,74,80,81"
253,B,442342287,10.68010,12.23024,8,0.95990,0.78737,0.83913,0.20131,0.00771,IJs,"9,10,36,37,62,63,89,90"
254,B,182947860,11.97400,13.13534,9,0.92963,0.79838,0.83775,0.55025,0.00501,IJs,"8,34,35,61,62,88,89,109,110"
255,B,254113345,11.04470,7.52781,5,0.94562,0.78941,0.83627,0.09292,0.01109,IJs,"13,27,67,94,104"
256,B,184595152,11.99800,13.50513,9,0.92898,0.79482,0.83507,0.24070,0.01797,IJs,"8,34,35,61,62,88,89,109,110"
257,B,270404572,10.07860,11.07141,7,0.94698,0.78684,0.83489,0.11433,0.00408,"CALNet,IJs","25,26,40,52,53,79,80"
258,B,93318550,10.91920,9.48442,7,0.95504,0.78335,0.83485,0.20439,0.00185,IJs,"10,37,63,64,90,99,100"
259,B,451210134,11.41260,9.57295,7,0.95797,0.78044,0.83370,0.15587,0.01275,IJs,"10,37,63,64,90,99,100"
260,B,267867010,11.93000,18.75801,12,0.96804,0.77563,0.83336,0.10832,0.01112,IJs,"15,16,17,55,56,57,75,76,77,82,83,84"
261,B,97964133,11.85720,12.66650,9,0.96755,0.77547,0.83310,0.22187,0.00102,IJs,"6,33,43,44,45,71,72,87,1751"
262,B,412186041,11.30340,9.95302,7,0.96419,0.77480,0.83162,0.34992,0.00176,IJs,"11,37,38,64,99,100,101"
263,B,147959137,11.49700,9.07963,6,0.96598,0.77378,0.83144,,0.01896,IJs,"7,33,87,108,109,110"
264,B,14666745,11.03390,10.69294,8,0.96598,0.77177,0.83003,0.02434,0.00054,IJs,"7,33,44,45,46,71,72,1751"
265,B,207243321,11.25310,12.04529,9,0.96446,0.77234,0.82997,0.10526,0.00008,"CALNet,IJs","7,33,44,45,46,71,72,87,1751"
266,A,395182898,8.27220,11.75060,8,0.95536,0.77594,0.82977,,,"Spec,IJs","11,12,38,39,65,99,100,101"
267,B,148463213,8.66600,11.68002,8,0.94631,0.77920,0.82933,0.00235,0.00753,"CALNet,IJs","6,7,33,34,61,87,88,109"
268,B,146466682,10.46200,10.34020,7,0.96751,0.76839,0.82813,0.09987,0.00524,IJs,"7,8,34,35,61,88,109"
269,B,257286490,10.70060,11.07073,8,0.96484,0.76383,0.82414,0.30647,0.01535,IJs,"11,12,38,39,65,99,100,102"
270,B,79062805,10.46000,7.89227,5,0.97483,0.75724,0.82252,1.05106,0.00334,IJs,"12,39,65,102,103"
271,B,329119936,9.14170,8.04310,5,0.97349,0.75427,0.82004,1.06881,0.00176,IJs,"11,38,65,101,102"
272,B,155452972,11.10030,11.03474,8,0.94771,0.76369,0.81890,0.24091,0.00004,IJs,"6,33,44,45,71,72,87,1751"
273,B,49052849,11.47580,7.00853,5,0.97632,0.75020,0.81804,0.16020,0.01347,IJs,"13,39,66,93,103"
274,B,421332380,10.88710,27.94534,20,0.93349,0.76831,0.81786,0.04840,0.00014,IJs,"14,15,16,26,40,41,53,54,55,56,59,60,73,74,75,76,80,81,82,83"
275,B,295489105,10.82770,13.63634,9,0.97382,0.74933,0.81667,0.27621,0.00297,IJs,"11,12,38,39,65,99,100,101,102"
276,B,324402265,11.71470,11.86664,8,0.94259,0.75993,0.81473,1.60016,0.00896,IJs,"10,11,37,38,64,65,99,100"
277,B,399262667,9.40974,11.83734,8,0.94057,0.75865,0.81322,0.88538,0.00006,IJs,"18,24,25,52,58,78,85,86"
278,B,175176327,10.04650,11.10032,7,0.95315,0.75242,0.81264,0.10103,0.00249,"CALNet,IJs","7,8,34,61,88,109,110"
279,B,269655738,11.77360,8.00058,5,0.97215,0.74294,0.81170,,0.01735,IJs,"12,39,65,102,103"
280,B,147088886,11.84200,11.57400,8,0.93903,0.75690,0.81154,0.20084,0.00739,IJs,"9,10,36,37,63,90,99,100"
281,B,424374075,11.32590,14.55720,9,0.97589,0.73604,0.80800,1.27923,0.00890,IJs,"12,39,65,66,93,100,101,102,103"
282,A,351701483,5.64772,8.95540,5,0.95980,0.74084,0.80653,,,"CALNet,Spec,IJs","25,26,52,53,79"
283,B,289866359,11.92700,10.65629,7,0.97489,0.73281,0.80543,0.38820,0.00793,IJs,"11,38,65,99,100,101,102"
284,B,29130723,10.84910,9.63314,6,0.94080,0.74707,0.80519,0.10252,0.01476,IJs,"8,9,35,62,89,110"
285,B,366959872,9.20640,9.15106,6,0.94578,0.74420,0.80468,0.05938,0.01070,IJs,"19,43,44,59,73,86"
286,B,460438507,10.82640,12.24844,8,0.94039,0.74453,0.80329,,0.00088,IJs,"10,11,36,37,63,64,90,99"
287,B,50282362,10.49230,8.85068,6,0.93355,0.74304,0.80020,0.13429,0.00287,IJs,"7,34,61,88,108,110"
288,B,460178325,10.07220,11.29687,7,0.93864,0.73975,0.79941,0.21957,0.01737,IJs,"10,11,37,38,63,64,90"
289,B,437112189,10.82240,8.23975,5,0.92952,0.74143,0.79786,0.05488,0.01506,IJs,"7,34,61,88,109"
290,B,70236466,9.95480,11.25022,7,0.94655,0.73366,0.79753,0.49619,0.00809,IJs,"14,40,41,55,74,75,81"
291,B,142583721,11.18030,15.11743,10,0.93469,0.73840,0.79729,0.00012,0.00033,IJs,"14,20,21,40,41,47,48,53,60,74"
292,B,65233955,11.56370,9.42701,6,0.95160,0.72884,0.79567,0.29406,0.00240,IJs,"14,15,41,55,75,82"
293,B,3755315,11.28120,10.96859,8,0.93858,0.73271,0.79447,0.00568,0.01402,IJs,"21,44,45,46,47,71,72,1751"
294,B,260349395,11.57280,13.16043,9,0.92157,0.73960,0.79419,0.06716,0.00370,IJs,"19,26,52,53,59,60,73,79,86"
295,B,245085582,11.24550,9.08355,5,0.96440,0.72040,0.79360,0.81726,0.00029,IJs,"14,54,55,81,82"
296,B,127301580,10.75640,12.42171,8,0.95872,0.72217,0.79313,,0.01412,IJs,"6,43,44,45,71,72,98,1751"
297,B,32356652,10.18470,7.51569,5,0.92611,0.73590,0.79296,0.02303,0.00970,IJs,"13,27,67,92,94"
298,B,53404737,10.62950,11.91031,7,0.96387,0.71771,0.79156,0.17259,0.01442,IJs,"6,7,33,87,108,109,110"
299,B,277088771,11.99060,13.78137,9,0.95567,0.71849,0.78964,0.16349,0.02460,IJs,"15,16,41,55,57,75,76,82,84"
300,B,446276575,11.71450,11.20319,7,0.96940,0.71250,0.78957,,0.01189,IJs,"11,38,65,99,100,101,102"
301,B,441937366,11.71760,11.76548,7,0.93799,0.72555,0.78928,0.61193,0.01598,IJs,"9,10,36,37,62,89,90"
302,B,367476595,10.56820,10.52094,7,0.95211,0.71903,0.78896,0.17191,0.01923,IJs,"12,39,66,93,100,103,104"
303,B,299904859,10.40740,11.50527,7,0.96222,0.71100,0.78636,0.01868,0.00733,IJs,"6,33,87,107,108,109,110"
304,B,401470223,11.72790,13.71219,8,0.91545,0.72748,0.78387,0.31117,0.00432,IJs,"8,9,35,36,62,63,89,90"
305,B,342662761,10.30180,8.43567,5,0.95276,0.71061,0.78326,0.26881,0.00286,IJs,"14,40,41,54,81"
306,B,452645732,9.37410,17.48643,10,0.93604,0.71763,0.78315,0.01502,0.00082,IJs,"10,11,12,37,38,39,63,64,65,90"
307,B,139829986,11.63410,18.53706,11,0.90314,0.72978,0.78179,0.21811,0.00531,IJs,"8,9,34,35,36,61,62,63,88,89,90"
308,B,363352492,11.48510,12.14880,7,0.96535,0.70302,0.78172,0.67275,0.00195,IJs,"9,10,11,36,63,64,90"
309,B,261695745,10.05550,12.87489,8,0.95595,0.69775,0.77521,0.14653,0.00932,IJs,"12,38,39,65,99,100,101,102"
310,B,143289443,11.07080,9.93758,6,0.93663,0.70461,0.77421,0.03288,0.01927,IJs,"13,27,67,94,104,105"
311,B,352048788,10.61790,16.31651,10,0.95433,0.69590,0.77343,0.17583,0.00640,IJs,"14,15,16,41,55,56,75,76,82,83"
312,B,220627974,7.71140,10.49775,7,0.93496,0.70372,0.77309,,0.01920,IJs,"9,10,36,63,90,99,110"
313,B,367170325,10.79020,10.33904,6,0.94031,0.70068,0.77257,0.15020,0.01484,"CALNet,IJs","14,15,41,55,81,82"
314,B,15247229,9.88658,8.51437,5,0.95437,0.69348,0.77175,0.14990,0.02000,"CALNet,IJs","14,15,41,75,82"
315,B,312489883,10.45200,11.57214,7,0.92198,0.70695,0.77146,0.15621,0.00152,IJs,"14,15,41,55,75,81,82"
316,B,141579259,10.42500,13.46746,8,0.92517,0.70557,0.77145,0.17817,0.01420,IJs,"8,9,35,61,62,88,89,110"
317,B,43333148,8.69589,9.47800,5,0.93760,0.69816,0.76999,0.02962,0.01275,"CALNet,IJs","25,26,52,53,79"
318,B,415141369,11.23610,11.86984,7,0.95017,0.69084,0.76864,0.16352,0.00011,IJs,"7,34,61,88,108,109,110"
319,B,464300453,11.78160,12.90480,8,0.92080,0.69775,0.76467,0.78080,0.00638,IJs,"9,10,36,37,63,64,90,99"
320,B,461408038,11.61840,15.05136,9,0.92043,0.69749,0.76437,0.12513,0.00031,IJs,"18,24,25,52,58,78,79,85,86"
321,B,208763757,10.42470,11.25372,7,0.92706,0.69383,0.76380,0.60548,0.01843,IJs,"12,39,66,93,100,102,103"
322,B,146204045,9.96810,14.19348,8,0.91032,0.69816,0.76181,,0.00686,IJs,"8,9,35,36,62,63,89,90"
323,B,115975419,11.39580,14.93762,9,0.94135,0.68272,0.76031,0.10051,0.01036,IJs,"19,43,44,45,59,71,72,73,1751"
324,B,467064293,9.80830,10.85020,7,0.93840,0.68081,0.75808,,0.01211,IJs,"10,11,37,64,90,99,100"
325,B,157473672,8.91710,12.76305,7,0.92407,0.67985,0.75312,0.00312,0.00335,IJs,"25,26,40,52,53,79,80"
326,B,77017197,10.94050,15.69496,9,0.88977,0.69360,0.75245,0.25538,0.00034,IJs,"8,9,35,36,62,63,89,90,110"
327,B,18938685,10.46680,12.56744,8,0.93215,0.67517,0.75226,0.02420,0.00147,IJs,"7,34,44,45,46,71,72,1751"
328,B,269400980,11.20470,9.83192,6,0.97237,0.65737,0.75187,0.15841,0.01184,"CALNet,IJs","7,9,34,35,61,88"
329,B,97568467,9.14112,10.65486,7,0.92666,0.67625,0.75137,0.02104,0.00265,"CALNet,IJs","6,33,45,71,72,87,1751"
330,B,91928718,10.86270,14.34363,9,0.92969,0.67348,0.75034,0.16307,0.01007,IJs,"6,33,43,44,45,71,72,87,1751"
331,B,115612489,11.53040,15.31281,8,0.91579,0.67873,0.74985,0.01375,0.00087,IJs,"24,25,26,51,52,53,78,79"
332,B,438542225,10.25780,11.48618,7,0.92373,0.67491,0.74955,0.04627,0.02155,IJs,"6,33,44,45,71,72,1751"
333,B,265369402,11.82210,15.75003,9,0.92755,0.67316,0.74948,0.01624,0.00160,IJs,"13,27,66,67,93,94,101,102,103"
334,B,67772767,10.93350,7.61108,4,0.96639,0.65576,0.74895,0.04517,0.00401,"CALNet,IJs","5,32,109,110"
335,B,323155226,10.92580,11.49911,7,0.92619,0.67131,0.74777,,0.00275,IJs,"10,11,37,38,64,99,100"
336,B,463185463,11.24040,13.35267,8,0.89994,0.68219,0.74752,0.56561,0.02481,IJs,"9,10,36,37,63,64,90,99"
337,B,231339631,11.92930,11.80614,7,0.93538,0.66577,0.74666,0.03692,0.00367,IJs,"6,7,33,87,107,108,110"
338,B,449630387,10.93150,10.06251,6,0.95253,0.65615,0.74506,0.47348,0.02333,IJs,"11,38,65,99,100,101"
339,B,361424150,10.78510,16.66656,9,0.92662,0.66709,0.74495,0.07406,0.00962,IJs,"9,10,11,36,37,38,63,64,90"
340,B,19064156,10.84970,10.98597,7,0.92324,0.66713,0.74397,0.02422,0.00100,"TTC4,CALNet,IJs","7,34,44,45,46,71,1751"
341,B,15782743,11.07950,10.32212,6,0.93024,0.66235,0.74272,0.62759,0.01783,IJs,"14,15,41,55,75,82"
342,B,412484721,11.79170,11.90614,7,0.93176,0.66130,0.74244,0.10193,0.02473,IJs,"11,37,38,64,99,100,101"
343,B,255619508,9.44890,19.72609,11,0.93374,0.65861,0.74115,0.00963,0.00252,IJs,"5,6,7,8,32,33,34,61,87,88,98"
344,B,295440174,8.56350,14.25680,8,0.91838,0.66315,0.73972,0.04478,0.00404,"CALNet,IJs","9,10,35,36,62,63,89,90"
345,B,144869645,11.96360,14.44605,8,0.92072,0.65458,0.73442,,0.00406,IJs,"7,8,34,35,61,88,109,110"
346,B,4506596,10.98810,13.23956,8,0.91319,0.65651,0.73352,0.11415,0.00625,IJs,"8,9,35,36,62,89,99,110"
347,B,438170014,9.93179,14.74829,8,0.92041,0.65198,0.73251,0.04680,0.00474,"CALNet,IJs","6,33,43,44,45,71,72,87"
348,B,365762493,11.04810,13.88937,8,0.91231,0.65513,0.73229,0.12321,0.00198,IJs,"15,16,55,56,75,76,82,83"
349,B,101960361,10.18760,9.40060,6,0.91016,0.65550,0.73189,0.05925,0.01440,IJs,"9,36,63,90,99,110"
350,B,462367917,11.00840,10.41712,6,0.92218,0.65033,0.73188,0.30552,0.01422,IJs,"9,10,36,37,63,99"
351,B,233785487,11.40080,20.05452,11,0.92352,0.64931,0.73158,0.30462,0.01169,IJs,"14,15,16,41,55,56,75,76,81,82,83"
352,B,185868471,11.90270,14.40626,8,0.91012,0.65334,0.73037,0.39197,0.00886,IJs,"8,35,61,62,88,89,109,110"
353,B,45534057,10.40620,11.86076,6,0.94786,0.63684,0.73015,0.42765,0.01104,IJs,"8,9,10,35,36,90"
354,B,395130914,10.24000,15.45006,9,0.90653,0.64807,0.72561,0.13968,0.01380,IJs,"11,12,38,39,65,66,99,100,101"
355,B,80771798,10.28000,9.92169,6,0.91758,0.64203,0.72469,0.02607,0.00139,"CALNet,IJs","6,33,45,71,72,1751"
356,B,40356010,11.88830,11.24499,6,0.93315,0.63304,0.72307,0.68688,0.01580,IJs,"14,40,41,54,74,75"
357,B,14744387,8.27900,9.02615,5,0.90706,0.64246,0.72184,0.00227,0.00850,IJs,"22,45,46,49,72"
358,B,331926543,10.48190,7.56255,4,0.90521,0.64158,0.72067,0.04041,0.00001,IJs,"7,34,61,88"
359,B,147973792,11.34940,13.04512,7,0.90965,0.63570,0.71789,0.03566,0.00231,IJs,"6,7,33,34,61,87,88"
360,A,52281550,10.16160,11.65838,6,0.90674,0.63666,0.71768,,,Spec,"6,7,33,87,108,109"
361,B,137965141,9.85595,11.33333,6,0.95795,0.61253,0.71615,0.19939,0.00875,IJs,"18,42,43,44,58,85"
362,B,24917590,11.16260,11.18964,6,0.93176,0.61993,0.71348,0.16723,0.00412,IJs,"8,9,35,62,89,110"
363,B,140948008,10.89780,8.01912,4,0.94029,0.61279,0.71104,0.25931,0.01004,IJs,"7,34,109,110"
364,B,274342850,11.49790,16.47091,9,0.91646,0.62189,0.71026,0.39721,0.00397,IJs,"14,15,41,54,55,74,75,81,82"
365,B,426763517,7.45257,17.10511,9,0.91372,0.62284,0.71011,0.00092,0.00006,IJs,"19,25,26,52,53,59,73,79,86"
366,B,337200525,10.36060,11.18212,6,0.89703,0.62856,0.70910,0.15288,0.02235,IJs,"13,39,66,93,103,104"
367,B,320239536,11.80290,12.63637,7,0.91435,0.61670,0.70599,,0.00515,IJs,"10,11,37,38,64,99,100"
368,B,376116431,10.66940,14.09094,8,0.89691,0.62410,0.70595,0.01730,0.00054,IJs,"18,19,25,52,58,59,79,86"
369,B,73092456,11.39760,7.80076,4,0.89801,0.62343,0.70581,0.05987,0.02091,IJs,"7,34,61,88"
370,B,318107431,11.37110,10.97258,6,0.92316,0.61198,0.70533,1.66813,0.02021,IJs,"10,11,37,38,99,100"
371,B,367436903,10.20390,10.88546,6,0.88458,0.62590,0.70350,0.00563,0.00411,"CALNet,IJs","20,44,45,46,47,60"
372,B,170005801,11.87030,7.93816,4,0.88957,0.62351,0.70333,0.18537,0.01715,IJs,"7,34,61,88"
373,B,43071406,11.70760,15.11601,8,0.88778,0.62138,0.70130,0.38523,0.00074,IJs,"14,15,41,54,55,75,81,82"
374,B,306945336,11.05760,8.85926,5,0.89925,0.61401,0.69958,0.06902,0.00865,IJs,"7,33,87,108,110"
375,B,387340861,10.30750,15.73810,9,0.87219,0.62052,0.69602,0.02874,0.00823,IJs,"7,33,44,45,46,71,72,87,1751"
376,B,134312411,9.31700,17.93844,9,0.90727,0.60284,0.69417,,0.00032,IJs,"6,7,8,33,34,35,61,87,88"
377,B,135483912,11.70030,7.85350,4,0.90133,0.59971,0.69020,0.18721,0.01044,IJs,"26,40,53,80"
378,B,115286739,11.54170,12.43959,6,0.90633,0.59526,0.68858,0.00162,0.00233,IJs,"24,25,51,52,78,79"
379,B,30975925,11.59940,7.90009,4,0.90721,0.59332,0.68749,0.44643,0.00589,IJs,"13,27,67,94"
380,B,157446323,11.14890,13.99844,7,0.88413,0.59747,0.68347,0.01795,0.00311,IJs,"25,26,40,52,53,79,80"
381,B,127722258,11.86080,10.70833,6,0.95947,0.56189,0.68116,3.12126,0.01310,IJs,"19,43,44,45,71,1751"
382,B,303201966,11.96670,15.02344,8,0.89166,0.59070,0.68099,1.92758,0.01164,IJs,"9,10,36,37,63,64,90,99"
383,B,235735125,5.77811,9.61118,5,0.89309,0.58816,0.67963,0.00500,0.00030,"CALNet,IJs","26,40,53,74,80"
384,B,103417307,7.62670,12.70646,7,0.88086,0.59056,0.67765,0.00319,0.01211,IJs,"9,10,36,90,99,100,110"
385,B,385624852,8.09810,16.61986,8,0.89095,0.58498,0.67677,0.01636,0.01192,"CALNet,IJs","9,35,36,37,62,63,89,90"
386,B,385702034,11.46570,12.70296,6,0.86780,0.59285,0.67534,0.23705,0.01888,IJs,"10,35,37,62,63,90"
387,B,120306168,11.85000,14.97906,8,0.87551,0.58606,0.67289,0.15750,0.00454,IJs,"10,36,37,63,64,90,99,100"
388,B,359417668,9.95740,9.29997,4,0.92324,0.56323,0.67123,0.03140,0.00585,IJs,"11,12,38,39"
389,B,125639641,11.59350,7.70309,4,0.92360,0.55837,0.66794,,0.01087,IJs,"7,33,87,110"
390,B,156318492,10.98880,14.00070,7,0.89410,0.57007,0.66728,,0.00926,IJs,"7,8,34,61,88,109,110"
391,B,111537642,10.78930,14.60934,7,0.90940,0.56228,0.66641,0.13626,0.00809,IJs,"7,34,87,88,108,109,110"
392,B,304679654,11.67780,13.33693,7,0.87927,0.57505,0.66632,2.78121,0.01587,IJs,"10,11,37,38,64,99,100"
393,B,358576949,11.00210,22.61198,11,0.88944,0.56862,0.66487,0.04073,0.00517,"CALNet,IJs","1,2,3,28,29,30,68,69,95,96,97"
394,B,273038414,10.73290,18.74871,9,0.87211,0.57343,0.66303,0.07942,0.00584,IJs,"14,15,41,54,55,74,75,81,82"
395,B,76761591,10.92070,11.96862,6,0.89663,0.56040,0.66127,0.09167,0.00319,"CALNet,IJs","13,39,66,93,103,104"
396,B,190893904,11.11320,14.06751,7,0.89738,0.55937,0.66077,0.21693,0.00651,IJs,"8,9,35,62,89,109,110"
397,B,171777882,7.98848,15.88135,8,0.88409,0.56321,0.65948,,0.01427,IJs,"14,15,54,55,74,75,81,82"
398,B,460905915,11.97380,15.31131,8,0.85557,0.57227,0.65726,,0.00988,IJs,"10,11,36,37,63,64,90,99"
399,B,3129914,11.26630,14.17414,7,0.89075,0.55611,0.65650,0.11724,0.00807,IJs,"8,9,35,36,62,89,110"
400,B,447054341,9.41180,13.54164,7,0.86997,0.56307,0.65514,,0.01903,IJs,"9,10,36,37,63,90,99"
401,B,306663866,11.05500,7.88875,4,0.91044,0.54081,0.65170,0.12852,0.01458,IJs,"7,33,87,110"
402,B,34807774,10.12240,14.83337,7,0.88428,0.55044,0.65059,0.14472,0.01811,IJs,"9,36,62,63,89,90,110"
403,B,438109190,11.16870,13.28642,7,0.89858,0.54344,0.64998,0.40550,0.01257,"CALNet,IJs","6,33,43,44,45,71,1751"
404,B,287842156,11.89680,10.37489,5,0.89874,0.54268,0.64950,0.05140,0.01760,IJs,"6,32,98,109,110"
405,B,241499928,10.71070,16.06250,8,0.90690,0.53355,0.64555,0.35938,0.00802,IJs,"11,38,64,65,99,100,101,102"
406,B,158330804,11.14540,11.35428,6,0.88560,0.54173,0.64489,0.15418,0.00346,IJs,"9,36,63,90,99,100"
407,B,170074213,11.99680,16.82847,8,0.88086,0.54085,0.64285,1.48312,0.01043,IJs,"14,41,54,55,74,75,81,82"
408,B,103555745,8.34480,15.19225,8,0.86570,0.54315,0.63992,0.02332,0.00737,"CALNet,IJs","9,10,36,63,90,99,100,110"
409,B,438538314,10.28540,15.94292,8,0.83862,0.55233,0.63822,,0.00231,IJs,"6,33,44,45,71,72,87,1751"
410,B,155450544,10.05150,15.93247,8,0.83811,0.55064,0.63688,0.26379,0.00874,IJs,"6,33,44,45,71,72,87,1751"
411,B,80061981,11.29630,8.70148,4,0.87602,0.52773,0.63222,0.05706,0.00064,IJs,"13,27,67,105"
412,B,78537511,11.74750,18.76032,9,0.82043,0.54344,0.62654,0.12383,0.00769,IJs,"9,35,36,62,63,89,90,99,110"
413,B,389138312,9.17939,13.56596,7,0.85168,0.52944,0.62611,0.00622,0.00067,IJs,"5,32,43,44,71,110,1751"
414,B,332958245,10.94180,8.56183,4,0.86646,0.52268,0.62582,0.10493,0.00934,IJs,"26,40,53,80"
415,B,445647475,11.47810,17.73414,8,0.85970,0.52199,0.62331,0.26992,0.01998,IJs,"9,10,36,37,62,63,89,90"
416,B,197791204,11.70180,17.68038,8,0.88110,0.51211,0.62280,0.01820,0.00263,IJs,"2,3,4,29,31,69,96,97"
417,A,300000680,8.40767,11.12076,5,0.87929,0.51276,0.62272,,,"Spec,IJs","14,40,54,80,81"
418,B,442590282,8.70980,12.01569,6,0.89897,0.50264,0.62154,0.17777,0.00587,IJs,"11,38,65,99,100,101"
419,B,309186957,11.68370,14.38010,7,0.88389,0.50854,0.62115,0.74080,0.01229,IJs,"11,37,38,64,99,100,101"
420,B,464125157,9.66800,16.20842,8,0.84749,0.52201,0.61966,,0.00829,IJs,"9,10,36,37,63,64,90,99"
421,B,339888314,10.61570,38.65828,18,0.86688,0.51341,0.61945,0.07373,0.00003,IJs,"3,7,8,9,13,33,34,35,36,61,62,63,67,87,88,89,90,94"
422,B,419788400,10.80470,14.46859,7,0.87260,0.50889,0.61800,0.44573,0.01533,IJs,"11,37,38,64,99,100,101"
423,B,270895673,11.56780,14.45852,7,0.91856,0.48574,0.61558,0.42053,0.01986,IJs,"11,38,65,99,100,101,102"
424,B,11934061,11.71530,8.09969,4,0.92039,0.48470,0.61541,0.17141,0.00074,IJs,"9,35,36,99"
425,B,75938206,8.86459,15.73435,7,0.84788,0.51290,0.61339,0.14075,0.00208,"CALNet,IJs","26,40,52,53,74,79,80"
426,B,182318053,10.19990,19.40456,9,0.85929,0.50745,0.61300,0.22168,0.00438,IJs,"7,8,34,35,61,62,88,109,110"
427,B,469251371,11.98430,15.74469,7,0.84153,0.51463,0.61270,0.61423,0.01849,IJs,"9,10,36,37,63,64,90"
428,B,148228019,8.24880,18.09157,8,0.86165,0.50169,0.60968,0.00289,0.00534,"CALNet,IJs","6,7,33,34,87,88,108,109"
429,B,460986929,10.93700,15.83146,7,0.83872,0.50940,0.60820,0.28478,0.01323,IJs,"10,11,37,38,63,64,90"
430,B,304169993,11.95090,14.56447,7,0.87065,0.49473,0.60751,1.52471,0.00978,IJs,"10,11,37,38,64,99,100"
431,B,310701394,10.89220,14.76137,7,0.86820,0.49524,0.60713,0.11000,0.01605,IJs,"9,10,36,37,63,90,99"
432,B,141751664,11.13340,19.91825,9,0.84916,0.50279,0.60670,0.00086,0.00128,IJs,"19,20,26,40,47,53,60,73,74"
433,B,434379605,11.05090,13.78643,7,0.84241,0.49890,0.60195,0.14347,0.01363,IJs,"6,33,45,71,72,87,1751"
434,B,446135547,11.12570,17.11987,8,0.83203,0.50321,0.60186,0.22380,0.01349,IJs,"9,36,62,63,89,90,99,110"
435,B,376387858,11.66540,17.11276,8,0.86456,0.48356,0.59786,0.93112,0.00557,IJs,"10,11,37,38,64,99,100,101"
436,B,135924897,11.78660,15.10483,7,0.84562,0.48781,0.59516,,0.00956,IJs,"9,10,36,37,63,90,99"
437,A,277566483,8.94680,24.28546,11,0.81944,0.49768,0.59421,,,"CALNet,Spec,IJs","15,16,55,56,57,75,76,77,82,83,84"
438,B,13880629,11.72920,15.68805,7,0.85307,0.47965,0.59168,1.41671,0.00222,IJs,"14,15,41,55,75,81,82"
439,B,219488804,11.21320,17.16120,7,0.85232,0.47900,0.59100,0.00056,0.01993,IJs,"24,25,50,51,52,77,78"
440,B,452183335,11.26810,9.57429,4,0.82117,0.48936,0.58890,0.25025,0.01955,IJs,"14,41,54,81"
441,A,103098373,9.04150,20.99842,9,0.82733,0.48484,0.58759,,,Spec,"19,25,26,52,53,59,73,79,86"
442,B,444544588,10.58180,16.35334,7,0.83368,0.48081,0.58667,0.28538,0.01136,IJs,"9,10,36,37,63,64,90"
443,B,443341516,11.35560,16.58974,7,0.84206,0.47565,0.58557,,0.00257,IJs,"9,10,36,37,63,64,90"
444,B,86280613,9.51730,9.57426,4,0.89262,0.45321,0.58503,0.00123,0.00643,"CALNet,IJs","20,21,47,74"
445,B,264412426,11.47320,18.79895,9,0.82275,0.47921,0.58227,0.04861,0.00157,"CALNet,IJs","7,33,44,45,46,71,72,87,1751"
446,B,145757605,11.97020,16.02104,7,0.83850,0.47237,0.58221,1.44791,0.00287,IJs,"7,8,34,35,61,88,109"
447,B,290258452,11.92630,17.54315,8,0.85311,0.46517,0.58155,2.56361,0.01461,IJs,"10,11,37,38,64,65,99,100"
448,B,97638612,7.70271,14.82279,7,0.88074,0.45315,0.58142,,0.00723,IJs,"6,33,43,44,45,72,1751"
449,B,120882016,11.77110,9.63560,4,0.81832,0.47760,0.57982,0.21582,0.01528,IJs,"6,33,87,110"
450,B,419645824,11.18530,17.77075,8,0.85232,0.46082,0.57827,,0.01353,IJs,"11,37,38,64,65,99,100,101"
451,B,59954662,11.84550,14.31249,6,0.87740,0.44967,0.57799,0.02254,0.00207,IJs,"6,33,87,108,109,110"
452,B,6997783,10.59820,14.50023,7,0.84552,0.46328,0.57795,0.03035,0.01376,IJs,"7,34,45,46,71,72,1751"
453,B,40620310,10.88870,21.99024,9,0.83748,0.46665,0.57790,0.43265,0.00669,IJs,"14,15,41,54,55,74,75,81,82"
454,B,16698875,8.69225,7.33275,3,0.85885,0.45422,0.57561,0.00346,0.01432,"CALNet,IJs","20,47,60"
455,B,61343289,10.57650,11.95846,5,0.91831,0.42778,0.57494,0.11688,0.00425,IJs,"6,33,108,109,110"
456,B,59090991,7.53640,14.79178,7,0.82741,0.46643,0.57473,,0.00086,IJs,"5,32,43,44,71,98,1751"
457,B,251165368,11.53660,7.29123,3,0.84161,0.45894,0.57374,0.12501,0.02072,IJs,"6,33,87"
458,B,1755400,11.33350,19.82293,9,0.82617,0.46395,0.57262,0.30219,0.02037,IJs,"19,43,44,45,59,71,73,86,1751"
459,B,422026957,11.27060,9.58788,4,0.83594,0.45913,0.57217,0.04625,0.01264,IJs,"7,34,61,88"
460,A,446092483,11.42180,9.62397,4,0.81598,0.46639,0.57127,,,Spec,"19,59,73,86"
461,B,27538818,11.94230,25.99194,11,0.79675,0.47152,0.56909,0.18981,0.01380,IJs,"15,16,40,41,54,56,74,75,76,81,83"
462,B,460055366,10.37220,14.97772,6,0.85553,0.44501,0.56816,0.10825,0.00252,IJs,"25,26,52,53,79,80"
463,B,91810725,11.40800,17.59941,7,0.81482,0.46173,0.56766,0.30097,0.01867,IJs,"14,41,54,55,75,81,82"
464,B,305490302,9.65610,15.72323,7,0.81763,0.45697,0.56517,,0.00323,IJs,"10,11,37,38,64,99,100"
465,B,157518980,10.93020,17.01707,7,0.82943,0.44914,0.56322,0.03792,0.00306,IJs,"25,26,40,52,53,79,80"
466,B,129517762,11.38000,16.84014,7,0.84816,0.44086,0.56305,0.21329,0.00879,IJs,"7,8,34,61,88,108,109"
467,B,109982241,11.96180,14.23442,6,0.83372,0.44623,0.56248,0.25873,0.00590,IJs,"7,34,61,88,108,109"
468,B,81150287,10.83510,16.83842,7,0.86385,0.42741,0.55834,0.04307,0.01987,IJs,"7,33,34,87,108,109,110"
469,B,445841369,11.98040,12.20635,5,0.83891,0.43685,0.55747,0.00792,0.00345,IJs,"16,22,23,49,76"
470,B,24668377,11.16030,21.55201,9,0.81673,0.44584,0.55711,0.01113,0.00090,IJs,"5,6,32,33,87,98,107,108,109"
471,B,356426521,9.92080,7.55210,3,0.83647,0.43709,0.55691,0.00556,0.00573,"CALNet,IJs","20,47,60"
472,B,310121875,9.45330,18.25505,8,0.81999,0.43774,0.55242,,0.02242,IJs,"10,11,37,38,64,99,100,101"
473,B,435215010,11.76120,13.56764,6,0.82121,0.43414,0.55026,0.32447,0.01100,IJs,"11,38,64,65,99,101"
474,B,31365783,11.44550,19.68838,8,0.81606,0.43624,0.55019,0.26583,0.02296,IJs,"8,9,35,36,62,63,89,110"
475,B,419027374,11.19840,19.54164,8,0.84949,0.42120,0.54969,0.22437,0.00610,IJs,"7,8,34,61,88,108,109,110"
476,B,419027258,11.31380,19.54685,8,0.85052,0.41978,0.54900,0.60852,0.01632,IJs,"7,8,34,61,88,108,109,110"
477,B,31803755,11.01200,19.76930,8,0.80939,0.43512,0.54740,,0.00093,IJs,"8,9,35,36,62,63,89,110"
478,B,467311583,11.73910,14.11336,6,0.82920,0.42053,0.54313,,0.00301,IJs,"10,11,37,38,99,100"
479,B,438201103,11.14680,18.19602,7,0.82340,0.41990,0.54095,,0.00061,IJs,"6,33,43,44,45,71,72"
480,B,466831198,11.97650,18.39679,8,0.79034,0.43368,0.54068,,0.01379,IJs,"10,11,37,38,64,90,99,100"
481,B,260273160,9.55410,17.78646,7,0.82855,0.41567,0.53953,0.68064,0.00042,IJs,"25,26,52,53,59,73,86"
482,B,73084613,9.99900,14.31168,6,0.85140,0.40363,0.53796,0.28676,0.02225,"CALNet,IJs","10,11,37,99,100,101"
483,A,336145520,10.35380,12.57637,5,0.82363,0.41408,0.53695,,,"Spec,IJs","12,39,66,93,103"
484,B,272960999,11.30190,15.11461,6,0.80019,0.42377,0.53669,0.12883,0.01606,IJs,"10,37,63,64,90,100"
485,B,155487147,11.77270,17.72913,7,0.81917,0.41526,0.53644,0.11842,0.00013,IJs,"7,8,34,61,88,109,110"
486,B,125496148,11.27500,10.02849,4,0.82131,0.40924,0.53286,0.15732,0.00301,IJs,"7,33,87,110"
487,B,153077621,9.44100,18.08313,7,0.80080,0.41693,0.53209,,0.00085,"CALNet,IJs","3,4,30,31,97,105,107"
488,B,106263869,10.57060,16.10436,7,0.80180,0.41561,0.53147,0.01753,0.01382,IJs,"9,36,63,90,99,100,110"
489,B,185876427,9.94290,18.73963,7,0.77655,0.42558,0.53087,0.07184,0.00303,IJs,"14,15,41,54,55,81,82"
490,B,460985583,10.60400,18.31880,7,0.77824,0.41416,0.52339,0.23687,0.00986,IJs,"10,11,37,38,63,64,90"
491,B,460985505,10.16060,18.31924,7,0.77804,0.41418,0.52334,0.19432,0.00849,IJs,"10,11,37,38,63,64,90"
492,B,115272596,9.82390,15.56753,6,0.80369,0.40151,0.52216,0.00084,0.01245,IJs,"3,30,97,104,105,107"
493,B,304721711,10.88210,13.42721,5,0.80133,0.39929,0.51990,0.10165,0.00506,IJs,"14,41,54,55,81"
494,B,1395349,11.57640,8.10008,3,0.80011,0.39901,0.51934,0.26835,0.00248,IJs,"13,27,92"
495,B,99248929,11.28020,16.15615,6,0.83036,0.38385,0.51780,0.14448,0.01266,IJs,"7,33,34,108,109,110"
496,B,459539874,9.77550,17.29694,7,0.79242,0.39964,0.51747,0.08797,0.02227,IJs,"10,36,37,63,64,90,99"
497,B,213521411,8.59688,13.75028,5,0.78145,0.39669,0.51212,0.25942,0.01197,IJs,"14,40,41,54,81"
498,B,80275362,10.99660,13.26553,5,0.80857,0.38320,0.51081,1.37137,0.01706,IJs,"7,33,87,109,110"
499,B,64531556,11.70180,15.63156,6,0.77311,0.39779,0.51038,0.11677,0.01750,"CALNet,IJs","14,15,41,55,75,82"
500,B,328918480,11.93960,17.53529,7,0.80103,0.38442,0.50940,1.19482,0.00833,IJs,"11,12,38,65,99,100,101"
```

### 40 formally detached leads, ranked on archive sector metadata

```csv
rank,tic,tmag,binary_period_d,archived_visits,archive_W1,archive_W2,archive_rank_score,in_coverage_top500,archive_sector_metadata
1,230128667,8.40838,9.97413,43,1.00000,1.00000,1.00000,yes,"14,15,16,17,18,19,20,21,22,23,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,59,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86"
2,160268701,8.63287,11.20719,11,0.99296,0.92682,0.94666,yes,"14,20,21,40,41,47,48,53,60,74,75"
3,306384700,8.61670,8.19192,8,0.98733,0.91929,0.93970,yes,"10,11,37,63,64,90,99,100"
4,263931812,11.03000,18.24167,17,0.99038,0.91123,0.93498,yes,"14,15,25,26,40,41,52,53,54,58,74,75,79,80,81,82,86"
5,6926230,9.39340,7.15843,6,0.99146,0.90542,0.93123,yes,"44,45,46,71,72,1751"
6,451596415,9.56420,9.92610,8,0.98230,0.88776,0.91612,yes,"12,13,27,39,66,67,93,94"
7,395182898,8.27220,11.75060,8,0.95536,0.77592,0.82975,yes,"11,12,38,39,65,99,100,101"
8,351701483,5.64772,8.95540,5,0.95980,0.74084,0.80653,yes,"25,26,52,53,79"
9,52281550,10.16160,11.65838,6,0.90674,0.63664,0.71767,yes,"6,7,33,87,108,109"
10,300000680,8.40767,11.12076,5,0.87929,0.51274,0.62270,yes,"14,40,54,80,81"
11,277566483,8.94680,24.28546,11,0.81944,0.49768,0.59421,yes,"15,16,55,56,57,75,76,77,82,83,84"
12,103098373,9.04150,20.99842,9,0.82733,0.48484,0.58759,yes,"19,25,26,52,53,59,73,79,86"
13,446092483,11.42180,9.62397,4,0.81598,0.46639,0.57127,yes,"19,59,73,86"
14,336145520,10.35380,12.57637,5,0.82363,0.41408,0.53695,yes,"12,39,66,93,103"
15,303592908,8.53434,16.41203,7,0.77950,0.41469,0.52414,no,"5,32,43,44,71,98,1751"
16,262126225,7.99630,15.26930,6,0.79114,0.34888,0.48156,no,"11,38,64,65,99,101"
17,265469420,11.38810,31.71044,10,0.77256,0.25985,0.41366,no,"1,27,67,94,95,101,102,103,104,105"
18,126700850,9.89020,25.57690,6,0.58529,0.18701,0.30649,no,"1,27,67,94,95,105"
19,81462274,9.88920,31.75470,8,0.57432,0.19008,0.30535,no,"10,36,37,63,64,90,99,100"
20,464570167,10.55840,31.67855,8,0.57011,0.18709,0.30200,no,"9,10,36,37,63,64,90,99"
21,39022841,11.32650,8.79674,2,0.62801,0.15778,0.29885,no,"20,47"
22,29052041,5.39270,26.30612,6,0.58260,0.17242,0.29548,no,"8,9,35,36,62,110"
23,386622782,5.65800,23.80953,6,0.61847,0.14795,0.28911,no,"43,44,45,71,72,1751"
24,400048097,9.53340,14.27684,3,0.55908,0.15592,0.27687,no,"17,57,84"
25,71877648,11.00880,32.39909,7,0.53522,0.13236,0.25322,no,"10,36,37,63,90,99,100"
26,458267524,9.15280,32.18534,7,0.51923,0.13684,0.25156,no,"10,36,37,63,64,90,99"
27,428064231,10.93490,36.83650,7,0.49756,0.14471,0.25057,no,"16,17,56,57,76,77,84"
28,67420030,9.49250,15.53484,3,0.52533,0.12669,0.24628,no,"18,58,85"
29,125236734,8.68020,20.17832,3,0.42470,0.08331,0.18573,no,"42,70,92"
30,461535014,7.28419,21.33865,3,0.43608,0.04995,0.16579,no,"54,55,81"
31,205609711,9.24320,23.30970,3,0.38102,0.06305,0.15844,no,"12,39,91"
32,56130043,6.95253,39.28381,5,0.37876,0.05760,0.15395,no,"5,32,98,109,110"
33,159730525,10.55180,44.92471,5,0.32611,0.05719,0.13787,no,"1,28,68,95,105"
34,403625251,5.71655,25.93953,3,0.35136,0.04429,0.13641,no,"18,58,85"
35,277502552,6.03540,99.76380,11,0.33498,0.04437,0.13156,no,"15,16,17,55,56,57,75,76,77,82,84"
36,238060327,11.80620,193.35875,18,0.29716,0.02466,0.10641,no,"6,7,8,29,33,34,35,39,61,62,66,69,87,88,89,93,96,98"
37,408036613,11.08680,33.87949,3,0.28172,0.02417,0.10143,no,"3,30,97"
38,332146607,6.64130,31.21988,2,0.20207,0.01929,0.07412,no,"21,47"
39,425279537,9.64713,35.02079,2,0.18947,0.00787,0.06235,no,"45,72"
40,166929994,11.63440,69.00390,2,0.09823,0.00201,0.03088,no,"33,87"
```

## Basically

**Keep the hunt. Change what you spend time on.** Get the first 10 real observing opportunities ready before worrying about filling 500 rows. Compare genuinely new systems with additional **usable** seasons on stars the project is already allowed to revisit. Budget against real time to verify a candidate, not just against runtime or P.

**Fix the loss you can demonstrate.** Petrova detected both known crossings of TIC 172900988 b and held both. Try a limited physical-pair rescue with gap and false-pair controls, and stop if it buys no recovery at the same reviewer burden. Don't relax every veto. ETVs and archival candidate lists are support lanes, not the main bet.

**Don't confuse the plan with a planet.** The full Gaia catalogue and 500 ranked leads give you work worth attempting, not 500 clean stars. A lot of bright hosts make a sub-Saturn dip less than 1,000 ppm. The best chance comes from new good time, the right host radius and flux, and an independent way to verify what dimmed. No planet is guaranteed, and no fence moved.

---
Claude's check (3 Dec 2026, 3:54 pm, own script on data/xmatch/ebs.csv and TTC table 3): union 12,514 unique TICs CONFIRMED; Prsa/TTC3 exact TIC overlap 0 CONFIRMED; finite P > 0 and 0 < Tmag < 13: 5,966 CONFIRMED; after Prsa Morph in [0, 0.5) keeping TTC3: Claude 3,726 against Donnie 3,733 (LIKELY the 6 duplicate Prsa TIC rows and which row is kept; does not change any decision).
