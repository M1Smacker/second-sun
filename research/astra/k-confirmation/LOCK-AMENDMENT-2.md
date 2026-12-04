# K confirmation lock, amendment 2 (Claude, 4 Dec 2026, 7:50 pm; written BEFORE any confirmation seed exists)

Source: Codex 045d report (branch astra/045d-k-finish). Both items are mismatches between LOCK.md text and code or sealed sources, found during qualification on old choosing fixtures. No confirmation outcome exists or was seen.

## 1. Untouched-star identity under planting
LOCK.md says: "On each planted trial, untouched stars must retain their respective no-plant identities. Any unexplained identity difference stops scoring." The reused scorer refuses on ANY difference. 045d found (one saved G3 choosing trial) three untouched neighbouring events whose `common` / `common_n` changed, one of them also changing tier: the cross-star common-moment flag counts events at the same time across stars, so a planted event can change a neighbour's flag. That is the pipeline's real behaviour, and B and K see it equally.

Rule from now on:
- A difference on an untouched star is **explained** only if (a) the only changed inputs are `common` / `common_n` and what follows from them (tier, B/K acceptance), AND (b) a planted event of that same trial lies inside the common-moment window of the changed event, by the existing flag code, checked per difference by script.
- Explained differences do NOT stop scoring. They are counted per trial, per recipe and per sign, reported in full, and the changed neighbour events count in the alarm gates (rule 2) exactly as they come out.
- Any difference failing (a) or (b) is unexplained and stops scoring, as LOCK.md says.
- Zero-injection identity (no plant anywhere) stays exact, with no exceptions.

## 2. Known-system placebo
LOCK.md asks to replay "the existing TOI-1338 known-system windows and placebo definition from the sealed T109 source". The sealed T109 sources contain no placebo definition. The placebo replay is recorded as NOT AVAILABLE; no placebo is invented. The window replay stays as written. This item is a diagnostic, never a gate, so no gate changes.

Nothing else in LOCK.md or amendment 1 changes.
