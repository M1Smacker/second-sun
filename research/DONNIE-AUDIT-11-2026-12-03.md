FIX 108 confirmed: one design TIC is the same physical star as a Fence B hold-out. Four Petrova bugs reproduced, but neither mask patch changed the ten locked local visits.

# Task 011: FIX 108 twins and local Petrova regressions

**Scope exception:** The first catalogue-only preflight imported Astropy too early. Windows ignored its XDG config override, so the library fell back to probing its default config location outside the mailbox; I did not verify whether that created a directory or found an existing config. No personal file was deliberately opened, and no photometry was loaded in that preflight. I removed that import from preflight and redirected Python’s home, app data, temp and cache into the mailbox for the actual replay. I did not inspect the profile to follow up.

Private Second Sun mailbox report. No source repo or target files changed. No experimental use of blind or sealed light, no event claims, and no external posting. Part A used public catalogue entries only; Part B3 touched only the verified local design light listed below.

## Timestamped work log (UTC, 3 Dec 2026)

| UTC | Action |
|---|---|
| 09:17:35 | Finished reading mailbox README and lowest unmatched task 011. |
| 09:18–09:21 | Read allowed sources and the FIX-QUEUE and Pass 9 evidence; locked and copied work into mailbox only. Queried TIC metadata without opening light. |
| 09:21:54–09:23:01 | Verified original checker red and proposed metadata checker green; ran unchanged, patched and six reverted synthetic regressions in the PC's project venv. |
| 09:22:28 | Strengthened the actual replay aperture guard from 180″ to 500″ before sample selection and before any light. |
| ~09:24–09:27 | Locked ten targets from public catalogue and local manifest only. Ran explicit public Gaia DR3 and known-catalogue checks; failed TAP requests were replaced by MAST catalogue-only requests. |
| 09:27–09:28:17 | First replay stopped on blank catalogue period before opening any FITS. Matched pandas NaN handling and completed all four mask variants on all ten, real and flip. |
| ~09:29:40 | Isolated a separate 97% geometry-only mask in one of the ten and verified no repeat-mask contribution. |
| ~09:30–09:32 | Completed DR3 all-list scan, validated all ten replay targets against final DR3, reran proposed fence checker on pinned final metadata, and rechecked source hashes. |
| 09:34:54 | Wrote and verified the single numbered outbox report. |

**Recommendations in order.** Date and quarantine the known Fence B alias without rescoring historical results. Keep all close resolved cross-cohort scenes out of future design samples pending explicit aperture/ownership review (one credible G1 scene described below); neither a <3″ rule nor unique TIC IDs catch those. Keep the four code regressions and patches as proposals; do not deploy to frozen Petrova. The next useful mask work is independent ephemeris quality and a focused fresh test of genuinely altered exposures, not a rollout based on sample-neutral code fixes.


## Part A · FIX 108 (catalogue only)

**CONFIRMED: 1 exact cross-fence alias, no additional distinct-TIC aliases in the whole-list scan.** Current TIC v8.2 says 1883519478 is a DUPLICATE of 424719589 (SPLIT); both TICs have identical coordinates and Gaia DR2/DR3 2138551219835016320. Design and protected Fence B membership collapse to the same object. The eleven other period/magnitude coincidences are very distant (the nearest unrelated pair is over 23.69° apart). NONE of those eleven are blends with each other. A separate pixel-scale scan found seven potentially shared scenes, including one likely Fence A alias in *eclipse signal* rather than source identity. No stellar light or event was opened for Part A.

**Scope of historical exposure.** The FIX-108 design member 1883519478 is G2 development (targets/g2_targets.csv:896); sealed 424719589 is line 821. R1 calls design_seen=1 as more than a file-list marker: it means the target appeared in design samples whose aggregate real-light counts were inspected (research/stage3/R1-PREREGISTRATION.md:10,17; Part A, C0, C1, C1f or C2), and the separate G2 dev work tuned the c6 flag (ibid. :17; G2-PREREGISTRATION.md:15–17). Therefore the physical star 424719589 was not independent of the design suite. The aliases both appear in the same external EB catalogue (Prša lines 919,969) with identical sectors 14,15,16,23 and matching independently listed depths/periods; separate TIC entries do not imply separate stars. This does not identify every internal trial or show its numerical verdict changed. research/stage3/FIX-QUEUE.md:105–108 already directs a dated SEEN erratum, not a rescore. Keep the later Donnie guard receipts separate: the Pass 8/9 guards explicitly denylisted 1883519478. Pass 8 lines 936–957 list 140659978 and 122707747 only in a timestamp-only draw; its lines 22–24 record >731″ minimum clearance for science light. Do not infer historical leakage merely from a star appearing in a catalogue draw.

### The twelve exact reproductions

Cohorts: **A** = blind G1; **B** = G2/G3 design_seen=0; **D** = G2/G3 design_seen=1. Positions are TIC v8.2 J2000 degrees; each cell lists TIC, cohort, coordinates, then exact Gaia DR2 → independently checked MAST DR3 ID. Separations are great-circle arcseconds. Source rows come from targets/r1_targets.csv; cut was |ΔTmag|≤0.05 and |ΔP|/min(Pa,Pb)≤0.0002 using the project catalogue, not today’s recomputed MAST magnitudes.

| TIC 1 · cohort · (RA, Dec) · Gaia DR2 → DR3 | TIC 2 · cohort · (RA, Dec) · Gaia DR2 → DR3 | Separation ″ | Verdict; R1 rows |
|---|---|---:|---|
| `92349924` **B** (313.65949185, -32.12324833) · `6781774908237245312` → `6781774908237245312` | `121947161` **A** (289.26574426, +40.25548687) · `2101267364655453312` → `2101267364655453312` | 272,940.167 | DIFFERENT; no shared scene; 722,110 |
| `120994036` **B** (73.96511676, +36.83549045) · `198313380384083584` → `198313380384083584` | `185109870` **A** (301.16914153, +44.64595614) · `2082083223217274496` → `2082083223217274496` | 316,896.021 | DIFFERENT; no shared scene; 1610,351 |
| `139032070` **B** (99.04825109, +37.23149558) · `943165339210525440` → `943165339210525440` | `267667898` **A** (284.41779647, +48.68090688) · `2131790494633826304` → `2131790494633826304` | 338,238.362 | DIFFERENT; no shared scene; 1633,371 |
| `176591772` **B** (87.57766939, -5.77060534) · `3022160060022264192` → `3022160060022264192` | `350743714` **D** (88.88620324, -57.29057396) · `4765618612685018368` → `4765618612685018368` | 185,508.827 | DIFFERENT; no shared scene; 889,1248 |
| `362104293` **D** (268.20774293, +68.45498129) · `1634694931163847552` → `1634694931163847552` | `394230860` **D** (47.80784178, -74.04435440) · `4640578061565461888` → `4640578061565461888` | 598,353.478 | DIFFERENT; no shared scene; 1268,1328 |
| `138895976` **B** (178.89522490, +26.64816773) · `4007134569396622336` → `4007134569396622336` | `402112785` **B** (11.24385420, -33.07619501) · `5006305659374785408` → `5006305659375110400` | 603,086.015 | DIFFERENT; no shared scene; 1631,1347 |
| `424719589` **B** (294.67159650, +54.97378946) · `2138551219835016320` → `2138551219835016320` | `1883519478` **D** (294.67159650, +54.97378946) · `2138551219835016320` → `2138551219835016320` | 0.000 | SAME STAR; confirmed cross B/D; 1380,1455 |
| `50486619` **B** (112.52959915, -17.18576611) · `3026973966749310208` → `3026973962448692480` | `64832327` **B** (338.86494593, +56.21633234) · `2006789285427606912` → `2006789285427606912` | 459,937.248 | DIFFERENT; no shared scene; 1512,1536 |
| `126865873` **B** (116.36261543, -26.23792887) · `5613913170926227840` → `5613913170926227840` | `189407474` **D** (142.75632250, -25.71777019) · `5661418601582774656` → `5661418601582774656` | 85,289.821 | DIFFERENT; no shared scene; 1621,1718 |
| `173254631` **B** (111.53312685, -39.05729981) · `5585753819135317504` → `5585753819135317504` | `385763935` **D** (138.54787319, -58.99538768) · `5300509098102232960` → `5300509098102232960` | 94,711.521 | DIFFERENT; no shared scene; 1699,1955 |
| `274948323` **B** (8.63807276, +74.83926520) · `539455765056690432` → `539455765056690432` | `449540209` **B** (160.87738374, -74.94118014) · `5228700577794807296` → `5228700577794807296` | 622,183.874 | DIFFERENT; no shared scene; 1823,2033 |
| `291512299` **D** (261.22042732, -56.94099460) · `5922261276974307712` → `5922261276974307712` | `376178898` **B** (294.39600102, +23.00249098) · `2020168864483778816` → `2020168864483778816` | 304,836.975 | DIFFERENT; no shared scene; 1852,1949 |

**CONFIRMED full distinct-TIC scan.** R1 contains 2,059 catalogue rows but only 2,056 distinct TICs (549 A, 803 B, 704 D). All 2,056 positions found. Scanning each of the 2,112,540 unordered distinct TIC pairs for an inclusive 3″ radius or same nonblank ID within DR2 or within DR3 returns exactly the one pair above; **0 beyond the 12**. Full position-row accounting instead adds exactly **three** zero-separation pairs outside the 12, all duplicate TICs inside G1 (two distinct period rows each): 270782003 (415,416), 273379486 (496,497), 394177355 (546,547). No cross-cohort implications from those three. No additional DR3 candidate-set collisions even when two positions could pick the same unadopted ID within 3″. This does not certify physical source identities for unresolved rows.

**DR3 completeness.** 2,056/2,056 requested at propagated J2016.0 coordinates, 2,055 with at least one Gaia DR3 source within 3″. Adopted 2,044 (1,904 with identical numeric DR2/DR3 ID and best position <1″; 140 uniquely close candidates with second nearest >max(1″,3× nearest)). Eleven inside the cone did not meet that rule; one had no source. Seven have neither a nonblank catalogue Gaia DR2 nor safely assigned DR3: 98064760, 146559012, 158490401, 158561566, 164413080, 260504147, 465088681. All seven have TIC positions. Numerical equality is not itself a cross-release crossmatch. For 402112785 and 50486619 the published DR3 IDs are different from DR2; the MAST cones put them at ~0.0053″ and ~0.0108″ from propagated TIC positions, respectively, and alternatives fail the isolation rule. The known alias’s same DR3 match is 0.00036″ from each identical propagated TIC position. Coordinate propagation uses TIC proper motion with pmRA interpreted as μαcosδ, as checked against observed DR3 positions. For null motion we did not pretend epoch propagation was measured. The official ESA DR2-neighbourhood request was rate-limited, Heidelberg timed out, and AIP sync POST was not accepted; the MAST DR3 positional join and cone checks succeeded. The assignment is astrometric, not a claimed authenticated DR2-to-DR3 neighbourhood join.

### Seven additional cross-fence scenes, 3–90″ (not identity hits)

**CONFIRMED proximity, ownership as labelled below.** A 90″ radius is a diagnostic scene margin, not an assertion that a given mask included a protected object. TESS pixels are ~21″; extraction masks and scattered wings span multiple pixels. The period+phase fingerprints below use *published catalogue values only*, not opened light curves. Stronger apparent depth is an ownership clue, not definitive without mask dilution or independent spatial localization. Protected catalogue comparisons are permitted; do not acquire the protected light to settle them.

| Protected → design TIC | Separation ″ | Catalogue fingerprint and disposition |
|---|---:|---|
| B 55222619 → D 55222620 | 4.438 | **LIKELY SHARED BLEND, owner uncertain.** The Prša fits at rows 2507/2503 share S9, periods 5.1961590/5.1962117 d and T0 within 55.3 s. Fainter B T=9.636 has 1.61% vs brighter D T=8.644 at 1.14% (2-Gaussian); B plausible but both are inside one TESS pixel and their apertures can overlap almost fully. R1:661–662. |
| A 122707725 → D 122707747 | 50.649 | **LIKELY shared eclipse from A; no direct light test.** Kepler KIC 5530881 (g1_targets.csv:430) establishes A’s 5.0825222 d EB independently. The bright design neighbor’s 10.166223 d clock is within 0.0116% of 2×, and Prša row 4365 / g2_chain_targets.csv:213 T0 is ~20.9 min from the extrapolated Kepler clock after 732 cycles. The design aperture reports ~0.102% depth; a Tmag 13.084 vs 8.013 object can in principle contribute ~0.93% at equal throughput, so this shallow shape is feasible if the captured protected flux and eclipse are sufficient. Exact leakage is not measured. R1:140,771. |
| B 140659980 ← D 140659978 | 21.836 | **LIKELY same eclipse leaking into B, plausible owner D.** Prša rows 210/3120 report 9.4400721/9.4400954 d, nearly identical secondary phase .47315/.47306 and near-agreement after 14 cycles (~80 s). D’s primary amplitude 34.2% vs B’s 4.9% (2-Gaussian), same shape at ~1 TESS pixel. A sealed extraction may chiefly recover the design star. R1:795–796. |
| B 258918831 → D 258918835 | 40.294 | **LIKELY shared eclipse, B plausible owner.** Prša rows 2764/4416: common S24–26, 5.98560/5.98646 d and T0 residual ~11.68 min after five B cycles, primary polyfit depth 2.18% vs 0.657%. R1:1038–1039. |
| B 264679884 ↔ D 264679887 | 33.466 | **LIKELY common clock, owner UNCERTAIN.** G3 TTC public catalogue table3_new_ebs.txt:4361: 13.818564 d, T0 1489.5797, depth 10 ppt. Prša row 4315: 13.78545±0.57953 d, T0 1475.757475, 2.72 ppt; extrapolate the B clock one cycle backwards and the forecast is ~5.27 min from the D epoch. Different masks and catalogue products make depths insufficient to assign which extraction is contaminated. R1:1059,1809. |
| B 286310830 → D 286310836 | 69.627 | **LIKELY B owns same eclipse.** Prša rows 2508/2594: T0 differs only 7.94 s, both S9, secondary phases .57239/.57207, primary depths 42.0% vs .912%. Reported 8.36859/8.37480 d differ by 0.00621 d (compare D uncertainty 0.00588 d); agreement in both eclipse times and depth contrast is much stronger than period alone. Potential B leakage into design despite >3 pixels. R1:1112–1113. |
| B 301741204 ↔ D 301741193 | 31.776 | **UNCERTAIN blend.** One shared S18; Prša rows 2009/4181 have 6.6790±.1162/6.8686±.1243 d, discrepant phase clocks; no defensible shared template or owner. Catalogue presence plus aperture proximity is not proof of the same eclipse. R1:1153–1154. |

For the five likely B scenes and likely A scene above, quarantine both scene pointings for new design work until authorized, catalogue/coverage-based review, and flag prospectively that design_seen is a **scene** property as well as a TIC property. One direct B alias is enough to require the erratum; potential blend cases are NOT additional confirmed contaminated units and should not be silently counted as further removals. Pairs that are merely close can remain documented without rewriting an old split. First cheap check: compare published target/aperture footprint information and independent binary ephemerides without opening sealed flux. For 122707725/747, if the independently released extraction-mask geometry excludes 122707725 and a conservative wing bound is below the required ~0.1%, the causal blend interpretation weakens. **Expected planet gain:** 0 direct discoveries from a catalogue guard, by design; impact on trial size/calibration and eventual sensitivity unmeasured.

### Public sources, exact artifacts, and byte ledger

- [MAST TIC v8.2 release notes (SPLIT and DUPLICATE)](https://outerspace.stsci.edu/spaces/TESS/pages/111023212/TIC%2Bv8.2%2Band%2BCTL%2Bv8.xx%2BData%2BRelease%2BNotes) and [MAST invoke service documentation](https://mast.stsci.edu/api/v0/_services.html#Mast.Catalogs.Filtered.Tic.Rows). Fresh 26 batches `Mast.Catalogs.Filtered.Tic.Rows`, 524,139 B accepted raw in `data/011-mast-tic-20261203T092109Z`; all returned internal per-row version code 20190415 (not a release-name override). Initial two-row identity probe also succeeded (small console-only payload).
- [MAST DR3 service](https://mast.stsci.edu/api/v0/_services.html#Mast.GaiaDR3.Crossmatch): 53 individual cone payloads 736,622 B under `data/011-mast-gaia-dr3-20261203T092542Z` and 17 accepted bulk crosses, 10,271,582 B, under `data/011-mast-gaia-dr3-bulk-20261203T092757Z`. Published catalogue columns only; no epoch photometry. Retained accepted catalogue response files only. Failed official TAP and CDS requests did not provide a usable catalogue.
- [Prša et al. TESS-EB catalogue and schema](https://archive.stsci.edu/hlsp/tess-ebs), file `hlsp_tess-ebs_tess_lcf-ffi_s0001-s0026_tess_v1.0_cat.csv`, 1,898,138 B under `data/011-tess-ebs-20261203T092417Z`. Code used public catalogue table rows, not photometry. [TESS pixel scale](https://heasarc.gsfc.nasa.gov/docs/tess/data_products.html).
- [Normalized catalogue](../work/011/catalog/crossmatch.csv), [pair receipts](../work/011/catalog/pair_results.json), [scan script](../work/011/catalog/join_and_scan.py), [scan log](../work/011/catalog/scan.log), [TIC fetch](../work/011/catalog/download_tic.py), [bulk DR3 fetch](../work/011/catalog/download_gaia_bulk.ps1), and [priority independent cones](../work/011/catalog/download_mast_gaia.py). Target input r1_targets.csv SHA-256 01d6d71a5b709cb68360acc409cfb5c04259feea680070b1662934941a0e0de; joined catalogue SHA-256 8db5e2842b79f1b48c2b404f302928e068580c6e7e4bb4a1597d7c7ee89359ec. Files are staged in the Donnie mailbox only; no target, repo or Git writes.
- Timestamps UTC, 2026-12-03: 09:18:52 README/task preflight; 09:19–09:20 two-row MAST probe; 09:21:09–09:21:27 full TIC query; 09:22:04–09:26:52 official TAP failures/backoff stopped; 09:23:51 failed CDS transport; 09:24:20 Prša metadata accepted; 09:25:42–09:26:09 priority cone check; 09:27:57–09:28:43 complete DR3 crossmatch; 09:30:17 pair scan. Part A used serial Python entry points/maximum three HTTP threads and set NUMBA_NUM_THREADS=2; no jobs belonging to anyone else were controlled.


### FIX 108 companion preflight and regression (Part A.5)

**CONFIRMED:** the current checker assembles sets from the literal catalogue TICs (source `research/astra/tools/fence_check.py:50–71`); the relevant history counter checks intersection against that set (`135–145`), and branch counts do the same (`165–173`). It does not resolve a different TIC naming a protected physical source. The controlled counterexample below imports no checker module and runs no checker main: it AST-extracts precisely the existing `fences` and `scan_sessions` functions, injects a synthetic single-record iterator in place of the private-history reader, and uses the current `targets/*.csv` metadata. The positive control names literal Fence B TIC 424719589 (one hit); the negative fixture names only its physical design alias TIC 1883519478 (zero hits when one was required).

**CONFIRMED:** the proposed standalone checker identifies the pair by the same exact Gaia DR2 identifier and a separation of 0.0″ and blocks the design-side alias. Synthetic controls also catch 3″ exactly, a near RA wrap match, Gaia DR2/DR3 same-release joins, explicit DR2/DR3 row bridges, absent identity/row, known hard deny, malformed or float-rounded inputs, and faithful handling of repeated TIC memberships. Proven 3.001″ nonmatch and cross-release numeral-only no-match. No protected light, local history, git command, or frozen pipeline read was needed for this checker fixture. All test runs used project Python 3.12.10 with bytecode writes disabled, a single Python process and NUMBA_NUM_THREADS=2. No files outside the mailbox were changed.

| Artifact | Filename |
|---|---|
| Proposed unified patch, new files only; not applied | [FIX108-fence-catalog-preflight.patch](../work/011/checker/FIX108-fence-catalog-preflight.patch) |
| Companion metadata checker | [fence_catalog_check.py](../work/011/checker/fence_catalog_check.py) |
| Baseline/patched fixture | [test_fence_catalog.py](../work/011/checker/test_fence_catalog.py) |

Patch SHA-256: `CBDA3FA434EF50DDFB9DC6B73A7C68A1CB4869AB59790D9F85FAD29C4C327556`. It is separate from the log check, data security, and release workflow. It reads only explicit frozen-target and normalized catalogue receipts. The catalogue receipt requires `tic,ra_deg,dec_deg,gaia_dr2,gaia_dr3` and an independently pinned byte SHA-256, preserving Gaia IDs as decimal strings. The algorithm computes spherical distances, includes a conservative rounding tolerance of 1e−8″, scans all three cohort types, and fails closed on missing rows, positions, or both Gaia IDs for a row. Unresolved or unclassified aliases should be curated before a new authorization. An identity/position collision can never grant design access; 3″ and Gaia alias testing does not estimate pixel blend risk at 3–100″. No assumption that the historical experiment was clean can be derived from this checker. This keeps the literal log audit separate; it does not retrospectively patch historical logs. Default stdout is counts only.

Expected genuine planets gained: **0 directly** (authorization/integrity work, not sensitivity tuning); any change in which candidate can be evaluated is unknown and not counted. Cheapest falsifier: run the legacy/patched fixture then replay the full normalized frozen catalogue; verify the known pair is blocked without a tolerance-driven sign change just above 3″, and investigate every real cross-cohort hit before allowing light access.

Verified real output, UTC:

```text
2026-12-03T09:25:56.2670737Z
legacy positive control: literal sealed TIC Fence B hits=1
Traceback (most recent call last):
legacy: actual fences + scan_sessions, 1 synthetic record naming the design alias; Fence B hits=0
  File "D:\second-sun-donnie\work\011\checker\test_fence_catalog.py", line 91, in <module>
    if p.parse_args().legacy:legacy()
                             ^^^^^^^^
  File "D:\second-sun-donnie\work\011\checker\test_fence_catalog.py", line 48, in legacy
    assert hits["records with a FENCE B id"]==1, "FIX108: literal TIC checker let Fence B alias through"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: FIX108: literal TIC checker let Fence B alias through
legacy exit=1
patched: known physical twin blocked; 0.0 arcsec and same Gaia DR2
PASS: alias, sky wrap, inclusive boundary, release namespace, incomplete snapshot, explicit deny, bridge chain, invalid-input, and repeated-TIC membership controls
patched exit=0
catalog SHA-256 f22c1d2c541eacb0a19d9807ea177cea22e0a6d25e167ee5a1dfbc7f1b975041; targets SHA-256 01d6d71a5b709cb68360acc409cfb5c04259fee3e680070b1662934941a0e0de
cohorts {'A': 549, 'B': 803, 'design': 704}; metadata rows 2056; collisions 1 (1 cross-cohort); blocked design 704; metadata gaps 12
424719589 1883519478 B/design 0.000000000 arcsec coordinate+gaia_dr2
BLOCKED: incomplete identities; do not use this catalogue to authorize design light
companion full-list exit=2
CBDA3FA434EF50DDFB9DC6B73A7C68A1CB4869AB59790D9F85FAD29C4C327556
```

**CONFIRMED input-shape check.** There are 2,059 period rows, 2,056 unique TICs. Fence A has 552 rows but 549 physical TIC identifiers, because TICs 270782003, 273379486 and 394177355 each supply two different-period rows. The patch deliberately merges repeated rows only when the cohort agrees; conflicting memberships stop the checker. Therefore the CLI prints the unique-TIC collision count; a row-level count must separately add the three already-known same-TIC pairs. The initial independently hashed MAST TIC DR2+position receipt resolves the one cross-fence physical duplicate, and the guard then refuses release because 12 rows lack both Gaia IDs in that *initial receipt* (2 A, 6 B, 4 design). This is an availability/provenance result, not proof those stars lack Gaia counterparts. It would be wrong to present exit 2 as an all-sky clean pass. Update to full DR3-normalized receipts remains separate.


### Independent final guard verification

I reran the companion checker against final MAST catalogue SHA-256 `8db5e2842b79f1b48c2b404f302928e068580c6e7e4bb4a1597d7c7ee89359ec` and the unchanged R1 list SHA-256 `01d6d71a5b709cb68360acc409cfb5c04259fee3e680070b1662934941a0e0de`. Actual stdout:

```text
cohorts {'A': 549, 'B': 803, 'design': 704}; metadata rows 2056; collisions 1 (1 cross-cohort); blocked design 704; metadata gaps 7
424719589 1883519478 B/design 0.000000000 arcsec coordinate+gaia_dr2+gaia_dr3
BLOCKED: incomplete identities; do not use this catalogue to authorize design light
expected-block-exit=2
```

This is a global fail-closed result, not 704 discovered collisions. Seven rows lack both identities but have positions; do not call the whole project demonstrably clean. The ten individually cleared B3 TICs were far from all protected positions in the pre-light receipt; I later independently verified that all ten have an adopted DR3, retain the same TIC DR2 seen in the lock, and none match a known protected DR3. The final snapshot is not misrepresented as having existed before the replay.

Historical caution: Pass 8 report lines 22–24 explicitly blocked the exact alias and state a 731.25″ minimum fence distance among its science files. Its `phases_design_lock.tsv` lines 936–957 lists 140659978 and 122707747 for timestamp-only work; these entries alone are not evidence that their photometry, or a protected neighbor's optical signal, was analyzed. Earlier local design use of the exact alias is documented in FIX-QUEUE line 106; do not modify or rescore the old runs. The resolved scene risks warrant checking metadata receipts of past design work, not looking at blind light.

**Unchanged source attestation:** repeated SHA-256 on `pipeline/petrova_mask.py`, `detect_v2.py`, `stage2_search.py`, `stage3_report.py`, `research/astra/tools/fence_check.py` and `targets/r1_targets.csv` before/after staged testing; all six match. No Git writes or frozen pipeline edits.


## Part B1–B2. Windows regressions: four defects reproduced and the proposed copies pass

**CONFIRMED:** Against byte-identical copies of local, unchanged pipeline files, **7/7 tests went red**. With the proposed patches applied to copies only, **7/7 went green**. Reverting each of six individual code changes (including all three separate infinity defenses) independently made its test go red again, **6/6**. This is regression evidence, not a fresh benchmark result or an authorization to change frozen Petrova.

### Work log and scope

| UTC, 2026-12-03 | Action |
|---|---|
| ~09:18–09:20 | Read mailbox README and 011 task; reviewed local Pass 9 diff/fixtures, three source files and event-stage caller. No command opened any real light or run data. |
| 09:20:30 | Created byte-identical baseline and isolated patch variants in work/011/regression. The build printed hashes; see build.log. Scoped Windows write approval covered only the mailbox folder. |
| 09:21:59–09:22:00 | Ran regression_suite.py using D:\second-sun\.venv\Scripts\python.exe, Python 3.12.10, NumPy 1.26.4, Pandas 2.3.3; PYTHONDONTWRITEBYTECODE=1, NUMBA_NUM_THREADS=2, math-library thread caps 1, one invocation at a time. |
| 09:22:57–09:23:01 | Ran the copies' existing petrova_mask.py synthetic self-test, independently: both printed `petrova_mask selftest passed`. |

Source bytes pinned by build.log: petrova_mask.py `04696823d64c895d78c5ac0e3a6153983f357ab19f730bca31030e7942d7f880`; detect_v2.py `266b1ae18ec5d7d61cfe06e3bccd099111e8bed3faf2642a56bbbc8e2525088d`; stage2_search.py `1fae9df3a632c13b0cb055b83b4da606dd78553cce4ea9ba7a25979342e9645f`.

For the mask fixtures, only the already-extracted run summaries are controlled; the cadence mask and comparison code are unchanged on the red pass. The P1 case feeds made-up primary event rows, four searchable sectors, and no on-disk data. The detector kernel test uses real box-scoring code on 400 synthetic, uniformly spaced 10-minute samples. To test each late zero-noise gate independently, supply the same synthetic score grid [8, +inf, NaN, −inf] to the real event entry points. The stage 2 imports that can reach files are stubbed and unexpected entry through the photometric or detrending boundary raises; no group function, catalogue file or FITS opened by this suite. The gate test is synthetic detection logic, not a full detrending/search pipeline test.

| Finding / code | Direct red → green output | Independent mutation |
|---|---|---|
| **CONFIRMED 1, cycle rounding**, pipeline/petrova_mask.py:139–154 | Same-orbit pair across phase-rounding cut, real one-orbit pair, true one-orbit pair straddling cut in reverse: both arms `[555, 555, 0]` → `[0, 555, 555]` masked cadences. | Restore independently rounded event cycles: `[555, 555, 0]`, FAIL. |
| **CONFIRMED 2, repeated cap charges**, same file:153–161 | Six cycles over a 24-day 1.44-minute grid, both arms `(966, [True, False, False])` → `(2898, [True, True, True])` for phase centers 1.1/2.5/3.3 d. Exact 25% cap accepts two bands, rejects the third: `[True, True, False]`; wrap, touch, and full-circle check passed. | Restore width sum rather than circular union: `(966, [True, False, False])`, FAIL. |
| **CONFIRMED 3, P1 event-dependent denominator**, pipeline/petrova_mask.py:220–238, pipeline/stage3_report.py:67–72 | With four known searchable sectors, keeping the matched pair fixed and changing only an unrelated event, baseline veto switches `[True, True]` → `[False, False]`. Patched call keeps `[False, False]` regardless of that event or arm. Reduce genuinely searchable sectors from four to three and the same pair becomes `[True, True]`; matching partner not in searchable set cannot count. Missing coverage explicitly raises while an empty set does not. | Remove the callback path and revert to the event-dependent count: red as above. |
| **CONFIRMED 4, nonfinite normalization and merge**, pipeline/detect_v2.py:203–219,222–238 and pipeline/stage2_search.py:65–74 | Flat dip `+inf=47 -inf=0 finite=0; inverted +inf=0 -inf=47` → all NaN in both arms, with finite noisy peak unchanged at `178.120701`. In both event entry points `selected=[(1.03, inf)]; strict JSON=STRICT_JSON_REJECTS` → `selected=[(1.0, 8.0)]` and a finite JSON event. | Revert normalization guard or either independent event-screen guard separately; all three mutations red in their own fixtures. |

The grading harness exits zero only when the expected reds and greens are all observed. Final actual stdout was `Unexpected results: 0`. Raw tests and all mutation outcomes: [results.log](../work/011/regression/results.log). Code: [regression_suite.py](../work/011/regression/regression_suite.py), [build.py](../work/011/regression/build.py), [build.log](../work/011/regression/build.log). Separate reviewable diffs: [cycle](../work/011/regression/bug1-cycle.patch), [cap](../work/011/regression/bug2-cap.patch), [P1](../work/011/regression/bug3-veto-api.patch), [finite](../work/011/regression/bug4-finite.patch); [combined](../work/011/regression/all-proposed.patch). Starting source copies are in regression/baseline; regression/mask-cycle, mask-cap and mask-cycle-cap separate the two mask knobs for B3.

**P1 integration explicitly NOT TESTED.** The tested proposal adds an opt-in replayable_sectors callback; the default path is the frozen behavior. Current stage3_report.apply_v7 still calls the legacy path. Do not ship that API patch as a production P1 fix by itself. The caller must supply a predeclared, source-keyed, arm-independent record of every actually assessable sector at each candidate phase and duration, including sectors with zero detections. Use per-sector eclipse clock and offset, eligible post-mask cadence and window support; no substitutions using count of events, raw sector presence, or union of one arm's detections. A missing record is unassessable in new-version use; do not silently switch to the old event denominator. Synthetic four-sector fixture proves the threshold under supplied coverage, not production construction of it.

**Decision, expected planets, and cheapest disconfirming tests.** Keep frozen code unedited. Track cycle/cap as distinct correctness fixes: for example if 1% of 0.35 otherwise observable worlds per 250 hosts fall only in a restored phase and half confirm, the ceiling is about 0.00175 regained confirmations per 250 before measuring pipeline recovery. For cap, a *net* 5 percentage-point loss of otherwise useful phase under that toy model could cost 0.00875/250 or free reviewer time by suppressing real impostors. Neither sign nor yield is measured by this fixture. First reject the lever if fresh paired pre-mask injections in the changed cadence windows and fixed-budget real negatives show no benefit; scale to an independent design cohort before versioning. P1 and finite-score fixes yielded **0 demonstrated extra planets**, expected gains unknown. P1 needs a held design panel with zero-event but replayable sectors and one-arm-only events (and check final tier, not just flag). The finite guard is defensive: kill as a discovery priority if a fresh real paired run finds no infinite score or masked valid competitor, while retaining the regression.


## Part B3. Ten local design-star replays: no change on this locked sample

**CONFIRMED:** The unpatched repeat mask, the cycle correction alone, the circular-cap correction alone, and both together selected identical cadences on ten visits from ten distinct allowed stars. **162,867** quality-clean input cadences; **24,551** masked and **138,316** kept in each production arm, for all variants. The arm-specific result below is not double counting independent data: current stage 2 masks **once using real flux** and supplies those timestamps to both real and inverted branches (`pipeline/stage2_search.py:144–187`, `pipeline/petrova_mask.py:139–174`). I also separately recalculated masks with `f → 2-f` to test the arm counterfactual; those results were exactly equal to real masks on all ten, not merely equal totals.

| Variant | Real: released / newly masked | Flipped, actual shared mask | Flipped, independently recomputed | Stars changed |
|---|---:|---:|---:|---:|
| Old to cycle correction only | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 10 |
| Old to cap-union correction only | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 10 |
| Old to both | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 10 |

| TIC | Cohort | Binary period d | Sector (SPOC 2 min) | Input cadences | Masked, every variant and arm |
|---:|---|---:|---:|---:|---:|
| 232967440 | G2 design | 7.06436 | 14 | 18,191 | 875 |
| 237117591 | G2 design | 6.79669 | 24 | 17,420 | 1,478 |
| 233722938 | G2 design | 10.75794 | 23 | 14,447 | 610 |
| 308050066 | G2 design | 11.17556 | 9 | 15,505 | 701 |
| 269126567 | G2 design | 13.67522 | 14 | 18,424 | 2,164 |
| 229689154 | G3 design | 16.42222 | 24 | 13,319 | 548 |
| 177077475 | G2 design | 23.42624 | 2 | 16,185 | 426 |
| 258389327 | G2 design | 26.54785 | 24 | 17,422 | 16,922 |
| 230086768 | G2 design | 34.92695 | 15 | 15,323 | 117 |
| 13389059 | G2 design | 30.55140 | 17 | 16,631 | 710 |

**CONFIRMED separate bottleneck, not a repeat-cap bug.** TIC 258389327 loses **16,922/17,422 (97.13%)**. I explicitly isolated the catalogue mask and it alone removes exactly 16,922; the repeat mask adds nothing. Prša row `recno=4414` in `data/xmatch/ebs.csv` has `e_BJD0=1.937125 d`, `e_Per=0.05782 d` and no finite secondary width. At `pipeline/petrova_mask.py:75–89` the primary and fallback half-phase secondary both get a large 3σ drift padding. With the catalogue errors set to zero as a diagnostic only, geometry marks 97 cadences; **do not remove uncertainty or adopt this counterfactual as a fix.** A forward eclipse-time validation on held-out design sectors could establish if a tighter, independently measured ephemeris is warranted. Cost 1–2 h for this star if clean sectors exist; direct measured extra planets 0, expected gain unknown. Kill if independent windows miss known eclipses or if fresh injections fail at unchanged real/flip budget.

**Fence, reproducibility and interpretation.** Used the project venv, frozen loader source copy, and actual unchanged/patched mask copies; no stage 2 search entry point, no photometry beyond the approved ten, no alternate product requests and no data downloaded for this part. Ten science FITS stayed on the PC; only aggregates, their hashes and exact archive-file identities are in the local receipt. Each candidate passed frozen cohort, hard denies, all 24 period/magnitude suspects exclusion, TIC/DR2 identity plus all-1352 geometric fence, local manifest path/name/size, symlink/hardlink guards and exact FITS TIC/sector/time-system/pointing. The smallest nearest-protected distance was **1,464.45″**, comfortably above the pre-light 500″ margin. All readers completed and all ten had a finite primary catalogue width; no replacement based on flux. Readiness lock and history: [README-replay.md](../work/011/replay/README-replay.md), [targets.lock.json](../work/011/replay/targets.lock.json), [mask_replay.py](../work/011/replay/mask_replay.py), [real aggregate JSON](../work/011/replay/mask-replay-results.json), [actual stdout](../work/011/replay/replay.log), [wide-window test](../work/011/replay/wide_window.py), [its output](../work/011/replay/wide_window.log). The first real-run command stopped on a blank public Prša period before any FITS open; the retry maps that to NaN as the current pandas reader does. Project bytes unchanged. Windows runtime caches for the real replay were kept under replay/runtime.

**Decision:** keep the synthetic correctness regressions. Neither mask change earns a discovery-priority promotion from these ten visits. Observed extra planets = 0; expected generalizable gain remains **UNKNOWN**. The cheapest test that could change the decision is a preregistered panel enriched for short periods, repeat-run candidates close to the wrap, or cap saturation; count both released and removed bits, then use fresh planted events and fixed real/flip review caps. Do not treat the ten zero differences as evidence the defects cannot occur elsewhere, and do not merge to frozen Petrova.



## Basically

One star was wearing two catalogue IDs and crossed the hold-out boundary. The rest of the twelve period/brightness pairs were chance matches, but a separate sweep found nearby resolved stars whose light can mix across a fence. The fence checker now has a real failing test for that exact alias. The four Petrova defects are real, but the two mask fixes recovered zero samples on these ten stars, so I would not sell them as a discovery gain. One star instead lost almost its whole visit because the catalogue eclipse timing is too uncertain to place a narrow mask; that is the better lead for a follow-up test.

