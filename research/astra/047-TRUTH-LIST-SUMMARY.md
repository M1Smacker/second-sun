# Known-planet truth draft, 047 / AS-047, node 3.2

**PARTIAL. Not sealed and not usable for scoring. Keep this package from Donnie.**

Counts below describe extracted entries, not the total number of transits in TESS.
Zero entries never means NONE IN TESS. All twelve systems remain incomplete.

| System | MEASURED entries | PREDICTED entries in metadata date envelope | NONE IN TESS established |
|---|---:|---:|---|
| Kepler-16 | 0 | 0 | No |
| Kepler-34 | 0 | 0 | No |
| Kepler-35 | 0 | 0 | No |
| Kepler-38 | 0 | 0 | No |
| Kepler-47 | 0 | 0 | No |
| Kepler-413 | 0 | 0 | No |
| Kepler-453 | 0 | 0 | No |
| Kepler-1647 | 0 | 0 | No |
| Kepler-1661 | 0 | 0 | No |
| PH1 | 0 | 0 | No |
| TOI-1338 | 9 | 4 | No |
| 2021 TESS system | 0 | 0 | No |

## MAST metadata snapshot

CONFIRMED as returned catalogue rows. TESS and HLSP timeseries searched within 2 arcsec.
Only single-light-curve file URLs counted; validation reports and multi-sector DVTs excluded.
These are downloadable catalogue products, not an inventory of locally held files.
Date envelopes do not establish observing cadence, gap clearance or usable light.

- Kepler-16: sectors 14, 15, 26, 40, 41, 53, 54, 55, 56, 73, 74, 75, 76, 80, 81, 82, 83; products CDIPS, QLP, SPOC, TARS, TASOC, TEQUILA, TESS-SPOC; 94 light-curve metadata rows.
- Kepler-34: sectors 14, 15, 41, 54, 55, 74, 75, 81, 82; products CDIPS, SPOC, TASOC, TESS-SPOC; 28 light-curve metadata rows.
- Kepler-35: sectors 14, 15, 40, 41, 54, 55, 74, 75, 81, 82; products CDIPS, SPOC, TESS-SPOC; 30 light-curve metadata rows.
- Kepler-38: sectors 14, 40, 41, 53, 55, 74, 75, 80, 81; products CDIPS, QLP, SPOC, TESS-SPOC; 35 light-curve metadata rows.
- Kepler-47: sectors 14, 15, 40, 41, 54, 55, 74, 75, 81, 82; products CDIPS, SPOC, TASOC, TESS-SPOC; 33 light-curve metadata rows.
- Kepler-413: sectors 14, 15, 26, 40, 41, 53, 54, 55, 56, 74, 75, 80, 81, 82, 83; products CDIPS, SPOC, TASOC, TESS-SPOC; 50 light-curve metadata rows.
- Kepler-453: sectors 14, 26, 40, 41, 53, 54, 55, 75, 80, 81, 82; products CDIPS, QLP, SPOC, TARS, TASOC, TESS-SPOC; 57 light-curve metadata rows.
- Kepler-1647: sectors 14, 15, 41, 54, 55, 74, 75, 81, 82; products CDIPS, QLP, SPOC, TESS-SPOC; 32 light-curve metadata rows.
- Kepler-1661: sectors 14, 26, 40, 41, 53, 54, 75, 80, 81; products CDIPS, SPOC, TARS, TASOC, TESS-SPOC; 34 light-curve metadata rows.
- PH1: sectors 14, 15, 41, 54, 55, 75, 81, 82; products CDIPS, QLP, SPOC, TESS-SPOC; 25 light-curve metadata rows.
- TOI-1338: sectors 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 96, 97, 98; products CDIPS, GSFC-ELEANOR-LITE, QLP, SPOC, T16, TARS, TASOC, TESS-SPOC, TGLC; 221 light-curve metadata rows.
- 2021 TESS system: sectors 21, 44, 45, 46, 47; products QLP, SPOC, TARS, TEQUILA, TESS-SPOC; 20 light-curve metadata rows.

## Sources and confidence

Read in full as text, tables, notes and captions: Kostov et al. 2020, [TOI-1338 discovery](https://arxiv.org/html/2004.07783), Sections I to VI and Tables 1 to 6; Wang and Liu 2024, [TOI-1338 follow-up](https://arxiv.org/html/2404.18415), Sections I to V, Appendices A and B and Tables 1 to 3. Figures were not visually inspected.
CONFIRMED: nine measured entries from Wang/Liu Table 1. One additional reported transit has no measured centre there. Section III.4 discusses timing bias in three measured entries. Predicted entries come from Table 3, with the published uncertainty retained. No scoring tolerance was chosen.
UNCERTAIN: completeness for every system and suitability of all extracted windows. Other downloaded papers remain FETCHED_NOT_READ. The report lists the discovery sources and follow-up leads explicitly.

## Decoys and seal

Zero certified decoys. The fixed rule is in 047-PROTOCOL.md. Internal gaps, binary eclipse exclusions and the final core/flank scoring rule are missing. Generation is deferred, not silently weakened.
Claude must check sources and complete the remaining evidence before a seal.
Private source rows, errors, conversions and metadata matches are in data/astra/047/truth-list.json.
Hashes establish identity only; the separate receipt file holds the truth and summary SHA256 values.
