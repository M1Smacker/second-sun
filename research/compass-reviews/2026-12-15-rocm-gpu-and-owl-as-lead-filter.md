# Compass review: ROCm GPU prompt + Owl as Petrova's replacement (15 Dec 2026, 6:40 pm)

Review only. Nothing installed, no code changed. Ahmed: "Don't start working yet, only plan."

## Inputs
1. Ahmed's pasted prompt "RX 6800 XT GPU Acceleration Using ROCm Nightly" (12 sections).
2. Ahmed's new direction: Owl must be able to replace Petrova entirely as the lead filter, and keep learning.

## What was checked (6:39 to 6:40 pm)
- Own PC, by script: Windows 11 Pro build 26300; RX 6800 XT, driver 32.0.21045.1000 dated 23 Jul 2026; C: 31.1 GB free, D: 275.4 GB free; .venv Python 3.12.10 with no torch, no torch_directml, no onnxruntime; Python 3.14.3 also installed; **AMD HIP SDK 6.4 already installed** (HIP_PATH = C:\Program Files\AMD\ROCm\6.4\). CONFIRMED.
- repo.amd.com/rocm/whl/gfx103X-all/ (AMD's own index): exists; torch 2.9.1, 2.10.0, 2.11.0, all "+rocm7.13.0"; Windows wheels for cp310 to cp313 (no cp314 on Windows). CONFIRMED (index page read by a Sonnet reader, 6:40 pm).
- AMD Windows compatibility page (releases through 7.2.1): GPU row lists gfx1201, gfx1200, gfx1100, gfx1101 only. gfx1030 not officially supported on Windows. CONFIRMED. Unified 7.13 docs not read: NOT TESTED.
- xbannn repo (1 star, single author): native Windows, torch 2.10.0+rocm7.13.0a20260421 from the nightly staging index gfx103X-dgpu; runs `irm unsloth.ai/install.ps1 | iex` as Administrator, 14 source patches, sitecustomize.py env vars, HIP_PATH set to 6.2 against a 7.13 torch (unexplained); test is an LLM fine-tune of 30 steps. Page read partly verbatim (40k of 66k chars).
- ssubedir repo (8 stars, 1 commit): ROCm 7.12 nightly + torch 2.10.0, venv only, no driver change; tested on RX 6800 ("Working"), 6800 XT only "Should work"; says official 7.2 wheels do not detect gfx1030 even with HSA_OVERRIDE_GFX_VERSION.

## Verdict on the GPU prompt: REVISE (approve the goal, cut the scope)

Correct and kept: isolated env; inspect before installing; prove real GPU kernels, not just detection; CPU parity with tolerances; FP32 first; no silent CPU fallback; ask before admin, driver or OS changes; rollback log; final label Fully / Partially / Unsuccessful.

Change, with reasons:
1. **Start from AMD's own index (gfx103X-all, torch 2.10.0 or 2.11.0 +rocm7.13.0, cp312)**, not the nightly staging index the community repos used. Same vendor, more stable path, matches our Python 3.12. Fall back to the staging index only if the gfx103X-all wheel does not see the card.
2. **Do not run the xbannn route.** It is an LLM (Unsloth) setup with an admin `irm | iex`, 14 patches and a global sitecustomize; none of it is needed for a small 1D CNN. Read it as a lead only.
3. **No system install expected.** The rocm-sdk wheels carry their own runtime; HIP SDK 6.4 is already present. Never set HIP_PATH to a version that does not match the wheel. New venv `D:\second-sun\.venv-rocm`, pip cache on D: (C: has 31 GB).
4. **Merge into Owl phase 0.** Owl phase 0 already had "a 5-minute GPU test". This prompt becomes that step, not a separate project.
5. **Cap it.** "No arbitrary time limit" conflicts with the 20% weekly ceiling. Cap: about 1 to 1.5 Claude points; stop rule: if two install routes fail to run a 1D conv backward pass, file "Unsuccessful" and train on CPU (Owl-J is 50k to 300k weights; the CPU can carry it).
6. **DirectML only if ROCm fails.** Benchmarking three backends triples the work for no decision.
7. **Synthetic light curves only for the backend test** (speed, parity). Any science claim uses the Owl dataset (real light, raw-flux plants). CASCADE-USP 2026 showed synthetic AUC 0.99 with real recall under 25%.
8. **Determinism:** MIOpen convolution can be non-deterministic; set deterministic flags and compare to CPU within tolerance. FP16 only after FP32 parity; science stays FP32 until shown harmless on 300 ppm plants.
9. **Downloads:** torch ROCm wheels plus SDK libraries are several GB (exact size NOT TESTED); told and logged per the download rule.

Where the GPU really pays: Owl-F (per-time over whole sectors) and the ever-learning retrains. For Owl-J alone it is a nice-to-have.

## Verdict on "Owl replaces Petrova, ever learning": APPROVE WITH TWO CHANGES

The goal fits the evidence: Petrova's biggest loss is detection (120 of 458 planted per sign lost there, 37 with no box at all, Codex 049c), and a learned per-time finder is the only thing aimed straight at that loss. Owl-J (judge) stays as the first step because it is cheap and builds the label store and trust; Owl-F becomes the replacement candidate.

### Change 1 (FLAG, important): the upside-down control breaks for a learned model
The scoreboard rule ("more planets, no more upside-down alarms") works because Petrova treats dips and bumps the same way. A network trained on planets learns "planets are dips" and will score upside-down light low for that reason alone. Its upside-down alarm count would fall without it getting any better on real false alarms. That would game the scoreboard. LIKELY (reasoning, supported by the shortcut-learning results in CASCADE-USP 2026; not yet measured on our data).
Proposal for Owl's scoreboard: (a) planted planets caught on the T156 bench (unchanged); (b) false alarms counted on a fixed, never-trained set of real light from held-out stars (star-disjoint, literature-checked, no known planet), at the same rate Petrova runs; (c) upside-down count kept as a secondary check only; (d) HD 191939 c 6/6 and the real TIC 172900988 b and TOI-1338 b transits kept. Needs Ahmed's yes because it changes his scoreboard rule for this model.

### Change 2: "ever learning" must stay inside the freeze rule
Settings are frozen per version and never tuned on results. Learning is allowed BETWEEN hunts, never during one:
- Label store with provenance: every hunt event that gets a firm answer (literature EB, systematics, known planet, Donnie or Claude verdict), plus new injections. Never sealed, blind, fenced or G1 data; never Owl's own unverified hits (self-training drifts).
- Retrain when about 50 new firm labels arrive or monthly, whichever first.
- Each retrain is a new frozen version (hash, data card, model card), gated on the bench and the never-trained set; worse means rollback.
- A fixed forever-test set and the T156 bench are never trained on.

### Revised Owl ladder (to apply to OWL-PLAN on Ahmed's go)
| Phase | What | Claude points (estimate) |
|---|---|---|
| 0 | GPU backend (this review), Codex 051 ceiling | 1 to 1.5 |
| 1 | Dataset + label store + never-trained set | 1 to 1.5 |
| 2 | Owl-J judge (adds and reorders only) | 1 |
| 3 | Owl-F finder, full sectors | 1.5 to 2 |
| 4 | Shadow mode: Owl-F and Petrova both run on the next batches; every disagreement checked | 0.5 per batch |
| 5 | Swap: Owl-F becomes the lead filter if it beats Petrova in every period, brightness and product bin on the new scoreboard; Petrova stays as second opinion | 0.5 + two keys + Ahmed's yes |
| 6 | Learning loop (retrain, gate, promote or roll back) | 0.3 per cycle |

Stop-rule edit: the Codex 051 ceiling (over Petrova's own events) now gates Owl-J only. It does not bound Owl-F, which finds its own events.

Total about 6 to 8 points over several weeks; this week has about 3 points of room under the 20% ceiling.

## Single best next step
On Ahmed's go: Owl phase 0 GPU step, AMD index first, capped at 1.5 points, report labelled Fully / Partially / Unsuccessful.
