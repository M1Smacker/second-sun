# 044: short dips lane, full-filter shadow test (Claude, 4 Dec 2026, 2:28 am; start after 042d is merged; runs on Sol medium)

Read `AGENTS.md` (every fence holds), then `research/DONNIE-AUDIT-SIDE-DICE-2026-12-04.md` (Donnie's pilot and Claude's recount) and the T192 entry in `research/stage3/BUILD-QUEUE.md`. Nickname: **short dips lane** (T192). Cap: 6 weekly points. Read narrowly. Outputs under `data\astra\044\`; code under `research/astra/t192/`. Never edit frozen files: the lane is a separate add-on queue beside the frozen 3 to 20 h grid.

## The question
Donnie showed at the scoring step that extra boxes of 0.75, 1, 1.5, 2 and 2.5 h more than double recovery of planted dips under 3 h (107 to 225 of 781) for 1 extra real and 1 extra upside-down alarm. Does that survive the **full filter** (Stage 3: C8 second product, vetoes, merging, tiers), and does it raise planets caught (P) on the T156 bench **without more upside-down alarms**?

## Steps (stop at the cap; report what is done)
1. **Preregister first**, as a committed file `research/astra/t192/PREREG.md` before any score is read: the design split (696 clean design stars only; drop 1883519478 and the 7 scene-quarantined TICs; prefer stars Donnie's pilot did not use, list both counts), plants (widths 0.75, 1.5, 2.4 and 4.5 h; depths 1,500, 3,500, 6,500 ppm; include plants within one eclipse width of a binary eclipse), both arms, the alarm caps (native and upside-down counts must not exceed stock), and the kill rules from Donnie's section 4 item 1.
2. **Build the lane** as an add-on: stock path untouched, short-box events merged only where no stock event sits within 0.1 d plus half the larger box; carry them through the same Stage 3 checks at their real effective width (check the binning grid supports it, report the effective widths).
3. **Prove identity:** with the lane switched off, the harness reproduces the frozen version's events exactly on a sample; report every difference.
4. **Run:** stock versus stock plus lane, same seeds. Report P on the design planets, short-plant recovery by width, depth, brightness, product (SPOC, FFI) and era, upside-down alarms and native background events, with whole-star intervals. A gain counts only if more planets are caught without more upside-down alarms.
5. Report `research/astra/reports/044-report.md`: plain verdict first (ADOPT FOR NEXT VERSION, NOT YET, or KILL, with the reason), then numbers, labels, files, commit hashes.

## Rules that matter here
Fence A and Fence B stars are never opened; no search, injection or plot on them. No keys, no `.env`. No threshold chosen after seeing results. Do not commit or run git writes; the runner commits. End with DONE, PARTIAL or BLOCKED and why.
