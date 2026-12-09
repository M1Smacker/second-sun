# RS-063: can four published networks become a learned dip finder (T196)? (9 Dec 2026, 3:19 am)

**Verdict: none of the four can be used as is. A learned dip finder stays possible only as our own small design, and WAITS on one cheap count (below). Nothing built. G1 untouched.**

Read: main text of all four arXiv HTML pages, in full (copies in `data/rs063/`). Appendices and reference lists NOT read. No code run, no model trained.

## The four papers (CONFIRMED from the text unless marked)
| Paper | Input | Needs a period? | Trained for | Code |
|---|---|---|---|---|
| TransitNet, arXiv 2606.18932 v3 | phase-folded, 4,096 bins | yes | Kepler, P 30 to 60 d, S/N 6 to 15 | none linked; data on request |
| DELOS, arXiv 2605.29428 v3 | phase-folded, 4,096 bins | yes | Kepler, P 100 to 150 d, 20 million synthetic views | on request |
| GPFC, arXiv 2312.02063 v2 | phase-folded, 256 bins | yes | Kepler, P under 1 d | none linked |
| Salinas et al., arXiv 2502.07542 v2 | whole 30-min sector (1,000 points): flux, centroid, background | **no** | TESS sectors 1 to 26, TESS-SPOC FFI | github.com/helemysm/FII_TransformerNN: source only, no licence file, no trained weights |

A name search on GitHub found no repository for the first three (LIKELY not public).

### Why the three folding networks do not fit
- A circumbinary planet's transits do not keep a strict period, and one TESS sector often holds one crossing. Folding is the whole mechanism of all three.
- GPFC's range (under 1 d) cannot hold a stable circumbinary planet around our binaries (LIKELY, general stability argument, not re-derived here).

### What their headline numbers rest on
- TransitNet "95.2% at S/N 6 to 8" is accuracy on **one** Kepler star, chosen for low residual systematics (TLS 86.9, BLS 73.9).
- "93.0% against 63.1% (TLS) and 60.0% (BLS)" is recall only, at thresholds picked by Youden's J, with no false alarm rate stated for that set.
- Injected signals are scored at the TRUE period; empty light curves are scored by the best peak, and for TransitNet that is "the most significant peak above the local background", a different statistic from the one used on positives. LIKELY flatters it; UNCERTAIN how much.
- DELOS: false alarms at score above 0.90 go from 1 of 3,493 (white noise) to 73 of 3,493 (shuffled real noise). A network judged on white noise looks far better than it is.
- GPFC: trained and compared on Gaussian noise; the authors call the absolute numbers likely optimistic.

### Salinas et al., the only non-periodic one
- Output is **one probability per light curve**. It does not say where the dip is, how deep or how long. It is a sector triage, not a dip finder.
- **Eclipsing binaries are negative training examples.** Every one of our hosts is an eclipsing binary.
- AUC 0.88, F1 0.82. Dropping background costs more (0.85) than dropping centroid (0.87).
- Found almost only large planets (mostly 0.75 to 1.25 Jupiter radii; none under 0.27); authors say shallow signals are still hard for it.
- **No injection-recovery comparison against any search.** Nothing shows it finds dips a box search misses.
- 214 candidates came out only after BLS, DAVE and eye vetting (about 20% to 25% pass each stage).
- Trained about 30 h on one NVIDIA GTX 1080 Ti.

## Ideas worth carrying over
1. Train on our own real design light with injections into the RAW flux, never white noise (all four; DELOS shows why).
2. Give a score at every time stamp (small fully convolutional 1D net on a window of a few days), not one per sector. Our design suggestion, not from any paper.
3. Extra channels: background and quality bits beside flux and the eclipse mask (Salinas ablation).
4. Binaries are the host, not the negative class.
5. **Symmetry rule (ours):** negatives must come from both signs equally, or the net learns instrument asymmetry and the upside-down arm stops measuring its false alarms.
6. Judged only at a fixed total of upside-down alarms, joined with the box search (T156 gate).

## How much could it win back? (our data)
- RS-025 (14 Nov bench, 1,098 planets): 408 never found = 205 weak (best crossing S/N under 5), 61 near misses (5 to 7), 71 no box at any crossing, 70 never searched, 1 other. The 141 with no usable data cannot be helped by any detector; stacking showed most of the weak pool is below what the data holds.
- Codex 049c waterfall (one key, quoted from brief 049d): 458 eligible planted planets per sign, 216 recovered; lost at detection 120 / 122, tiering 70 / 67, support 37, mask 12 / 13, windows 3.
- Ceiling from the near-miss pool: 61 of 1,098 is 5.6 points, about 4 after tiering (older bench, my arithmetic). Realistic gain for a learned finder: **0 to 3 points, UNCERTAIN, my estimate, NOT TESTED.**

## Hardware
PC: i7-8700K, 16 GB, RX 6800 XT. AMD's Windows ROCm PyTorch lists I found cover Radeon 7000 and 9000 only, not RDNA 2 (LIKELY unsupported; current matrix page not opened): https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html . A small 1D net should train on the CPU in hours (estimate, NOT TESTED); DirectML or Linux are other routes (NOT CHECKED).

## Plan change
Before any training: run question 1 of `research/astra/inbox/049d-attack-the-two-big-losses.md` (split the 120 detection losses into below-threshold floor, within 30%, and clearly above). No new method needed. Suggested gate, set before looking: if "within 30%" plus "clearly above" is under 30 of 458 per sign, drop T196; otherwise a one-week bounded pilot after Recipe K and G1. Waits for Ahmed. Donnie 051 asks the same question and would repeat much of this.

## Correction (9 Dec, 3:27 am)
The floor split asked for above was already done by Codex 049d on 8 Dec (branch `astra/049d-two-big-losses`, not merged): by box noise low 52 / 55, near 26 / 26, above 5 / 3, no valid box 37 / 38. Near plus above 31 / 29 of 458 sits on the suggested gate of 30, so it decides nothing. Replaced by the oracle ceiling test, brief 051.
