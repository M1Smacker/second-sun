Model/effort: runtime model and effort unverified; requested Sol medium.

# 045h: Recipe K fresh test, whole-set identity check

Tree node 1.6. Clock read: 5 December 2026, 00:57 Kuwait.

**Plain verdict: PARTIAL.** Amendment 5 is implemented and synthetic regression checks pass. Full choosing reproduction, the all-file FITS identity check and subsequent raw qualification are launched as a detached preparation job. They have not been assessed to completion. No final qualified execution seal, confirmation seed or confirmation launch.

**Branch:** `astra/045h-k-whole-set`, unchanged. No Git writes, commits, branch switches, pushes or external actions. The runner owns committing. The pre-existing `.codex_run.lock` is preserved.

## Findings

1. **CONFIRMED, implemented whole-set restoration.** `research/astra/scripts/045h_science.py`, `Scorer.identity_check`, restores all untouched events' `common_n`, `sap_burst_n` and `burst_n` together, then runs the inherited ranking chain. It now compares the entire restored untouched mapping against the no-plant mapping, field by field. A downstream event can differ without its own count changing, provided the complete counterfactual reproduces the old set. Duplicate identities and membership changes still refuse. Every changed count still undergoes the frozen-window contributor recount and planted-host-only membership check. Actual changed events remain in the alarm accounting.

   This build uses 045h copies of the preceding 045g helpers so its runtime, caches, journals and generated files stay under `data/astra/045h/`. The preceding build and frozen pipeline were not edited. The active scorer is shared by reproduction, raw plants and the proposed driver in this build.

2. **CONFIRMED, failing-before and passing-after synthetic regression.** `045h_amendment_checks.py` executes the previous per-event method on a same-host, different-sector partner fixture. It refuses even though the partner's own counts stay unchanged. The amended method accepts the whole restored set. Six invalid fixtures refuse, including a foreign-host change, unrelated input change, missing untouched membership and corrupted values for each count. Disabling the whole-set equality check lets an unrelated input mutation pass, demonstrating that the new gate can fail. Added and removed contributors and strict window boundaries also pass. Evidence: `data/astra/045h/amendment-checks.json`.

   Scope: the fixtures execute extracted frozen count functions, with a small synthetic ranking/cascade implementation. They are not a substitute for the complete choosing reproduction or a proof of frozen orbit-lock semantics on real events.

3. **CONFIRMED within synthetic scope, producer checks.** The following commands were run with the project Python, `-I -B`:

   - `045h_input_guard_checks.py`: listed read allowed, unlisted read refused, incorrect hash refused.
   - `045h_checks.py`: 4,400 planned attempts, scalar comparison, real child interruption/resume, unchanged second resume, comparator mutation and corrupted-output refusal.
   - `045h_integration_checks.py`: 6,400 aggregation rows, parent-depth mutation refusal, changed-neighbour alarm accounting, exact synthetic inference, missing-coverage refusal and driver transaction recovery.
   - `045h_driver_checks.py`: actual stage controller with synthetic science callbacks, 4,400 filesystem markers and 2,000 parent rows; interrupted execution resumes, repeated resume preserves markers, corrupted completed output refuses.

   Their JSON receipts are under `data/astra/045h/`. These are producer checks. The driver fixture replaces authorization and seed callbacks with synthetic callbacks and draws no seed. It does not establish real seven-worker science throughput or independent review.

4. **CONFIRMED, static and execution-boundary checks.** `045h_delivery.py` parsed all 22 new Python sources, checked whitespace and forbidden characters, verified the 12 frozen pipeline originals against sealed byte hashes, and executed a science CLI refusal before seed handling. `seed.bin` and `seed-journal.json` were absent in this output directory. Byte equality establishes source identity, not semantic correctness. `045h_guarded_check.py manifest` wrote a candidate `execution-seal.json` with 36,930 pinned files and status `INCOMPLETE_NO_SEED`. That file is explicitly not a final execution authorization.

5. **NOT TESTED to completion, both full choosing reproductions.** The detached chain runs G3 in full, followed by G2 in full. It requires the unchanged choosing comparator to pass B and K on both signs. G3's earlier 354/354 result is not reused as proof for this build; G2's earlier partial result is not called a pass. `045h_chain.py` writes per-field summaries, with trial, recipe, plant sign and event sign, after each completed campaign. Full private before/after witnesses stay in data. No final explained-field counts are claimed yet.

6. **NOT TESTED to completion, package-wide FITS identity.** `045h_sky_check.py` first runs physical population authorization, then checks every available sealed design FITS through the actual `045c_runtime.Runtime.check_file` method. It checks path, clean membership, sealed size/hash, header host/sector, sky position and clock. It reads no light-curve arrays and applies no exclusion. Failures are retained privately, with counts by campaign. The requested final failure counts are pending in `sky-check.json`.

   Scope: all available design FITS in the package visit list. Shared reference FITS used only as permitted momentum-dump machine inputs are not reclassified as design-host light or opened by this sky scan.

7. **NOT TESTED to completion, remaining real qualification and timing.** After both choosing campaigns pass, the chain builds a candidate manifest, runs the bounded seven-worker raw identity measurement, both full-context zero identities, paired bounded raw plants, known-window replay, unlisted-read refusal and throughput calculation. A failed stage stops the chain. The sky receipt retains its failures even if independently allowed bounded checks pass. No sky mismatch is waived and none can produce a qualified execution seal.

   `045h_metrics.py` reports measured bounded throughput and metadata-based raw-work projections with their exclusions. It does not convert them into a measured complete-confirmation wall-time range. That final range and complete driver read-set qualification remain unestablished at hand-back.

**Engineering concept:** restoring inputs for one event can miss a dependency through its partner. Restoring the complete set and recomputing every downstream decision tests that dependency without inventing exceptions for individual final flags.

## Detached state and exact command

The launcher succeeded at **00:57:14 Kuwait**, coordinator **PID 6840**. Its planning finish is **08:57:14 Kuwait on 5 December**, UNCERTAIN, not a measured confidence interval. The eight-hour estimate covers preparation only, based on the preceding saved-event reproduction cost plus the all-file check and bounded work. No post-launch healthy-log inspection or progress polling was performed.

The exact launch command already executed was:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/045h_launch.py
```

That launcher starts `045h_chain.py` with Windows detached, new-process-group and breakaway flags, redirects stdout/stderr, uses one numerical thread per worker, and refuses a duplicate launch. It launches qualification only. The raw measurement uses seven workers as the brief explicitly requests, counts Python processes and checks CPU before starting. No other process is stopped.

State and evidence:

- `data/astra/045h/launch.json`: successful spawn receipt and expected finish.
- `data/astra/045h/qualification-progress.json`: current stage, completed stages and terminal failure or completion.
- `data/astra/045h/sky-progress.json` and `sky-check.json`: whole-package FITS check.
- `data/astra/045h/choosing-reproduction-g2.json` and `choosing-reproduction-g3.json`: saved choosing replay results.
- `data/astra/045h/explained-summary-g2.json` and `explained-summary-g3.json`: counts including downstream fields, available after campaign completion.
- `data/astra/045h/chain.stdout.log`, `chain.stderr.log` and stage-specific logs: private diagnostics.

This receipt establishes successful launch, not continued liveness after hand-back. No final qualified detached confirmation command is supplied: the science entry point still refuses unconditionally, and qualification is pending. A placeholder merge SHA would not make that command executable or authorized. The candidate manifest must not be relabelled as a final seal on this evidence.

After the chain is terminal, one producer evidence inventory command is:

```powershell
& D:\second-sun\.venv\Scripts\python.exe -I -B research/astra/scripts/045h_delivery.py
```

It reports evidence, preserves the launch refusal and does not authorize or launch science. Do not use it to inspect healthy intermediate reproduction outputs.

## What I did NOT check

Terminal sky failure counts; complete G2/G3 reproduction and explained-field totals on this build; real guarded bounded plants, raw/final zero identity and known-window results on this build; final seven-worker throughput; complete-confirmation wall-time range; all production read paths; a qualified execution seal and reviewed authorization implementation; independent review; the full fence-check tool; confirmation seed or fresh outcomes; usage-panel readings. No threshold, lock, amendment, input exclusion or scientific verdict was changed.

## STOP SIGNS hit

Incomplete qualification blocks the final execution seal and seed. A future FITS mismatch must remain a reported blocker for Claude, with no local exclusion. Any unexplained identity difference stops the detached chain. The coordinator does not promote a successful bounded subset into complete read closure or execution authorization.

## QUEUE PROPOSALS

Node 1.6: retain this existing preparation task as PARTIAL until the detached receipts are terminal and reviewed. This is the same recipe and the authorized amendment, not a new candidate.

## IDEAS

None outside the brief.

## Disagreements with Claude

None. Pending results cannot support a final qualified seal or confirmation command yet.

## Questions for Ahmed

None.

## Usage

Predicted before implementation: 25 five-hour / 4 weekly points, cap 5 weekly, bounded 60 tool calls. Actual NOT VERIFIED because no usage panel is exposed; no measured usage-compliance claim. Lesson: separate source-level regression evidence, successful detached launch and terminal scientific qualification.

Next: Codex should assess the terminal qualification receipts to resolve the seal blockers, one bounded review with usage unmeasured; no human decision is needed unless the FITS check reports failures for Claude.

PARTIAL, whole-set check and synthetic checks complete; detached full reproduction and raw qualification pending, no final seal, seed or confirmation launch.
