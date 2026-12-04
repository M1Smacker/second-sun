# 047 preparation protocol, AS-047, node 3.2

Decision: establish an auditable, pre-light truth set for the known-planet check.
Cap: 5 weekly points; at most 60 tool calls after setup. Usage meter unavailable.
Requested model: Sol medium; runtime model and effort not independently exposed.

All downloaded metadata, paper text, identifiers and timings go only under
`data/astra/047/`. No light curves, images or pipeline modules are opened.
This overrides the brief's older output destinations. Donnie must not receive
this preparation package or its sources before his answers are sealed.

## Fixed decoy rule, written before extracting timings

No decoys are certified until the complete multi-planet transit exclusion
windows, binary eclipse exclusion windows and observing gap intervals are known.
For each accepted transit window, use the same star, sector, product and full
window length. Derive an ordered candidate list from SHA256 of
`SecondSun-047-decoy-v1|system|planet|sector|transit_source_row|counter`.
Map the first 16 hex digits uniformly to the permissible sector interval for
the window centre. Try counters 0 through 9999, in order. Accept the first
window whose full extent lies inside known observing coverage and outside all
published transit uncertainty windows, binary eclipse uncertainty windows,
and already selected truth or decoy windows. Require the same core and flank
coverage rule as the final scoring contract. Never replace this rule after
viewing light or outcomes. Unspecified coverage rules or missing gap metadata
mean DEFERRED, never a claim of an empty window. Require one accepted decoy per
truth window before seal. Product start/stop metadata alone cannot locate
internal gaps. No artificial windows are generated to fill missing evidence.

## Truth acceptance

MEASURED requires a published individual transit centre, its time convention,
source table/row or exact sentence, and uncertainty or explicit missing-error
flag. PREDICTED requires a published transit prediction with its uncertainty
window, or a validated dynamical ephemeris including uncertainty propagation.
A binary eclipse epoch, a conjunction epoch or a mean planet orbital period
is not automatically a planet transit ephemeris. Do not extrapolate a linear
period across moving stars without a source establishing its validity.
NONE IN TESS requires affirmative coverage and transit visibility evidence.
Otherwise use UNRESOLVED. Table predictions stay PREDICTED even when their
dates are now in the past. No new orbit fitting is authorized by this brief.

Hashes establish file identity only. Claude must independently check the
sources before a completed list is sealed. A partial file must refuse use as
a scored truth key.
