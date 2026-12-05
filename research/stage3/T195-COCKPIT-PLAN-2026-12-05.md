# Cockpit (T195): the Petrova instrument, Claude's master plan (5 Dec 2026, 10:30 pm)

Status: **PLANNING ONLY. Nothing is built, no builder jobs run, no frozen file is touched.** Ahmed: "we will work on this more later, not get on building it as soon as possible." Donnie's research feeds this plan (`D:\second-sun-donnie\work\t195\PLAN.md`, task `inbox\026-t195-v2-plan-and-claude-kit.md`).

## 1. What Ahmed decided (5 Dec 2026, 10:20 pm)
- The instrument is **for all of us, not only for Ahmed**: Ahmed, Claude, Codex and Donnie all work through it, each in their own role, while Ahmed keeps complete control of the Petrova filter **inside the rules**. Nobody becomes the only operator. AI stays a major part of the project; the app is built for us, not for astronomers in general, and it will keep changing.
- The project's discipline goes **into** the app: Ahmed, as founder, still cannot open the sealed G1 list and start on it; the same must hold in the application.
- Answers to the one round of questions: (1) enforcement = **interlocks plus a sign-off ledger**; (2) first release = **a headless versioned engine call, then a small console** (targets, launch and watch runs, candidate with decision trace and light curve); labs later; run from a launcher into the venv, no installer; (3) builders = **Claude and Codex equally, Donnie helps in some aspects** (Ahmed does not trust Codex alone for a build this big); (4) Donnie's research = **tiered, keep the two-hour floor**.
- **Not yet decided: when building may start.** Default until Ahmed says otherwise: planning only; no build jobs before Ahmed's word; my suggestion is not before the Petrova 1.1 freeze and G1 so the meters stay on the main line.

## 2. Principles (mine, from the 5 Dec assessment, revised by Ahmed's answers)
1. **AI-optional core, AI-native workflow.** Every validated operation runs locally with no AI service. Claude, Codex and Donnie operate through the SAME engine call and the same ledger as Ahmed, never through a side door. (This replaces the brief's "no AI" wording; the point of it, no hard dependency on any AI account, stays.)
2. **Expose before create.** The app first exposes what Petrova already does (targets, runs, settings, decision trace, rejected signals, light curves). New science (pixel lab, photodynamics, ETV or TTV modelling, sweeps) are Tree nodes with their own validation and arrive only as validated capabilities, never inside the app brief.
3. **One engine path.** GUI, CLI, mailbox agents and tests all call one versioned engine. No forked science.
4. **Small, boring, tested, documented.** Independence from AI for running things is real only if the code is small enough to read. Feature count is not discovery.
5. **The app is a seatbelt, not a second key.** Real claims still need two keys and Ahmed's yes. The ledger records and refuses; it cannot authenticate who is typing, so a break-glass is logged and flagged in every report.
6. **Evolving software.** Versioned configs with migrations, a small capability registry so new labs plug in, and old runs always open as they were run (never re-read with today's settings).

## 3. The interlock and ledger core (the part that is ours)
- **Actors and roles:** Ahmed (lead, second key, approves phases and claims), Claude (first key, architect, auditor, freezes versions), Codex (builder, benches, reviewer), Donnie (third key, eye, researcher, rehearsal operator). Each action is stamped with actor, time, engine version, config hash.
- **Run classes:** Frozen (official), Design (design stars only), Sealed (one-shot). Class decides what the run may read and what it may print.
- **Fence refusal:** fenced stars (Fence A, Fence B, scene quarantine, K fresh-test stars, exam hosts) are held as hashed membership. A Design run on a fenced star is refused without displaying any id. The same membership blocks autocomplete, cache, logs, plots and exports.
- **Spend ledger:** every held-out set looked at once is marked spent, permanently, with who and when.
- **Sign-off ledger:** Sealed or one-shot actions, version freezes, merges of science changes and outward claims need two different keys signed off, in an append-only, hash-chained record. Identity options (per-actor signing key in each actor's own folder, separate Windows accounts) are an open design question for Donnie's pack, with their limits stated plainly (all agents currently run as the same Windows user).
- **Break-glass:** Ahmed may override, with a typed reason, permanently logged, printed at the top of any report that touches it.
- **Rule catalogue:** the rules above are extracted from `AGENTS.md`, `CLAUDE.md`, Donnie's README, `LOCK*.md` and the Tree, each with its source line, so every interlock traces to a written rule.

## 4. Phases (my proposal; Ahmed approves each)
- **P0 Discovery and inventory** (Donnie research, free now): Petrova architecture audit, tool references, interlock and agent-interface specs, golden-run fixtures plan, work breakdown. Ends with the Claude start kit (section 7).
- **P1 Engine call:** one headless, versioned call `run(config) -> manifest` over the existing Petrova, no hard-coded paths, no global state; golden-run equivalence against today's scripts on design stars (zero-difference proof PLUS an independent check, because zero-difference proofs carry old bugs forward). A new version or wrapper; frozen files are never edited.
- **P2 Rules core:** actors, run classes, fence refusal, spend ledger, sign-off ledger, run manifests and provenance, startup self-test (arm symmetry by period, brightness and product bins; fixed planted-set recovery; "runs" is never "validates").
- **P3 Console:** targets, launch and watch (jobs, resources, resumable), candidate view with decision trace, light curve lab (true axes, no silent downsampling), rejected-signal list. First increment must do real science.
- **P4 Labs, one at a time, each validated:** injection and recovery, benchmark centre, experiment lab (hash-locked clones), pixel and contamination, circumbinary. Candidate dossier modelled on SPOC and Kepler DV reports.
- **P5 Maturity:** notebook only if the book cannot do it, reports, offline manual and training, reliability, backups, session bundles that a second key can re-run.
Reorder only if dependencies say so.

## 5. Builders (Ahmed's answer, my split proposal for him to confirm later)
- **No agent audits its own code.** Cross-review: what Claude writes Codex reviews, and the reverse; Donnie tests as the rehearsal operator (can he run a full authorized workflow from the manual alone) and writes fixtures and the manual.
- **Claude:** engine contract, rules core (interlocks, ledgers, manifest schema), architecture decisions, final review and version seals. This is the trust-critical code, so it is mine and Codex reviews it.
- **Codex:** console and plots, importers and acquisition, job runner, packaging, tests, benches; plus the review of my core.
- **Donnie:** golden fixtures, manual and training, usability rehearsal, reference notes, the acceptance test for each phase.
- Cost note: building burns my weekly meter and Codex's. I plan the briefs so a Codex job can run a whole module overnight, and I keep my own writing to the small core.

## 6. Biggest risks (honest list)
1. Opportunity cost against the main line (K seal, AI eye test, Petrova 1.1 freeze, G1) and the 28 Dec stop rule: same meters, same attention.
2. Scope: 37 sections is a multi-year product; the phase gate is "does real science", not features.
3. Petrova is research scripts (hard-coded `D:\second-sun`, global dataset module, module-level caches, from one module read; LIKELY general): P1 is more than half the real work.
4. A frictionless experiment lab invites tuning on results; the interlocks must ship before any lab does.
5. Maintainability of a large AI-written app by one non-developer lead; keep it small.
6. Identity: agents share one Windows user, so sign-off proves intent, not identity.
7. Packaging hazards: numba and the pinned numpy 1.26; no installer in v1.

## 7. Claude start kit (what I need after my reset, Tue 8 Dec, 1:00 am)
Donnie writes `D:\second-sun-donnie\outbox\T195-CLAUDE-KIT\` (spec in `inbox\026`): `00-START-HERE.md` (one page: verdict, decisions, open questions, what to read in what order, written for a reader with almost no usage left), then the decision memo, architecture audit with machine-readable inventories, engine-call contract and config and manifest schemas, interlock and rule catalogue, agent-interface spec, reference notes (tiered), work breakdown with per-module estimates, golden-run fixture plan, risk register, and **draft briefs** (unsent) for the first Codex jobs. I read `00-START-HERE.md` first and only open the rest on demand.

## 8. Open items for Ahmed (later, not now)
1. When may building start (default: his word; suggested after Petrova 1.1 freeze and G1).
2. Confirm the builder split in section 5.
3. Approve each phase when its turn comes.

## 9. What stays closed during planning
No change to any frozen Petrova file, no build job, no fenced light, no exam or key material, no outward claim. Donnie's closed list (README) applies in full to T195 research.
