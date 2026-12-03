# T184 Kepler-47 check: FROZEN registration (Claude, 3 Dec 2026, 11:14 pm)

Nickname: **Kepler-47 check**. Replaces the draft `T184-KNOWN-PLANET-WINDOWS-DRAFT-2026-12-03.md` (kept unchanged as history). No flux of any window below has been opened for T184. Nothing here may be edited after this commit; a change is a new registration with a new date.

**Plain line:** known circumbinary planets as a test of Petrova. Pile (a) is published past transits (scored before, reused, never re-tuned). Pile (b) is Kepler-47 transits forecast for 2027 to 2028, locked now before the light exists, scored when it arrives. Forecasts are never counted as planets found or missed in P.

## (a) Known events (unchanged from the draft)
TOI-1338 b (S89, S93, S96, S98; T109 scoring reused) and TIC 172900988 b (S21; S44 to S47 negatives). No re-tuning.

## (b) Kepler-47 (TIC 271548206 = KIC 10020423; Tmag 14.67, just fainter than the design limit 14)
Centres are Donnie's single N-body solution (BTJD, TDB, GR and light travel time omitted). Half-widths are the original tolerance plus Codex 041b's model margin, rounded up. Engineering tolerances, NOT probability bounds.

| Sector | Planet / star | Centre BTJD | Half-width (d) | Model T14 (h) | Role |
|---|---|---:|---:|---:|---|
| 119 | b / A | 4593.78822 | 1.021 | 4.79 | test |
| 119 | c / A | 4600.39706 | 2.218 | 6.33 | test |
| 121 | b / A | 4642.89824 | 1.021 | 4.81 | test |
| 126 | b / A | 4786.21538 | 1.021 | 3.78 | test |
| 127 | b / A | 4834.41916 | 1.021 | 11.28 | test; sector end may clip it (centre about 0.08 d before the approximate end) |
| 119 | c / B | 4597.80653, 4598.82235, 4602.68680 | 2.218 | | diagnostic only |
| 126 | b / B | 4787.94342 | 1.021 | | diagnostic only |
| 127 | b / B | 4834.30227 | 1.021 | | diagnostic only (grazing, impact 1.07) |

S120 is on a chip with no model transit: a blank, not proof of none. S122 to S125 are not on any chip (below), so their model events (S122 b/A and b/B, S124 b/A, S125 d/A and d/B) are not tested.

## Checks done before freezing
| Check | Result | Label | Evidence |
|---|---|---|---|
| Forecast times vs a second, independent integration | 10 of 10 within 19.87 s of Donnie's | CONFIRMED (shared published initial state, so not fully independent physics) | `research/astra/reports/041b-report.md`; `data/astra/041b/kepler47.json` |
| Historical fit to Orosz et al. 2019 transit table (full paper read in 041) | 87 rows matched; b max 0.021 d, c max 0.208 d | CONFIRMED | `research/astra/reports/041-report.md` |
| Camera schedule snapshot S119 to S127 | HEASARC sector dates, SHA256 bf57c2be... | CONFIRMED (day boundaries only) | `data/astra/041b/schedule_snapshot/sector.html` |
| On chip | tess-point 0.9.5.post1 (Claude, 3 Dec 11:12 pm, at TIC ra 295.29791, dec 46.92047): S119 cam 2 ccd 4; S120 cam 2 ccd 3; S121 cam 2 ccd 3; S126 cam 4 ccd 1; S127 cam 4 ccd 2; S122 to S125 none. Agrees with Donnie (audit 7 section 5) | CONFIRMED for the current pointing table; future pointings can be re-planned, so recheck at the first read | `data/tesspoint-venv-2026-12-03` |
| Identity of the target | MAST TIC query returns KIC 10020423 (Kepler-47) at those coordinates; not on any of our star lists (Donnie) | CONFIRMED | this file |
| Code hashes | orbit script 35906f47...; forecast JSON 5dc97138...; source paper 13d3ab02... (full values in 041b report) | CONFIRMED | 041b report |

## Left for the first read (2027), registered now
1. Recheck the pointing table and the fence lists (identity and proper motion) for TIC 271548206.
2. Scoring as in the draft: blind route (frozen Petrova once per full sector, output sealed before joining to windows; tier 1 / found but held / not recorded; only evaluable windows with at least 70% clean points in the template and baseline on both sides) and a separate forced route (durations 0.7, 1.0, 1.3 x model T14; at least 99 matched control families). Product order: SPOC 2-min, then TESS-SPOC, then an approved alternative. Uncertainty clustered by conjunction.
3. Petrova version used is the newest frozen version at that time, named in the score file.
