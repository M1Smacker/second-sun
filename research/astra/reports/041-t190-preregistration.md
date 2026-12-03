# T190 preparation, node 1.7

Status: awaiting runner commit. No real-data comparison may run until this file,
the selection script and the draw fingerprint have been committed. The user
prohibits Git writes in this session. Synthetic fixtures and catalogue metadata
selection are preparation, not a measured gate result.

Decision: ADOPT for a future version only if a validated secondary clock gains
planted dips without increasing native or upside-down alarms. Never edit the
frozen filter. Do not reinterpret any sealed verdict.

Population: the 696 clean design stars after the explicit deny and seven scene
quarantines. Require a usable catalogue primary width and missing usable
secondary phase/width under the stock catalogue loader. Sort ascending by
SHA256 of UTF-8 `T190-041-v1:` plus the decimal catalogue identifier. Take the
first 20 without replacement; retain unavailable stars as failures of coverage,
never replace them after inspecting light. The private draw is under 041.

Metadata preparation produced 248 eligible stars and selected 20. Draw SHA256:
`383504f8f7f527058b42edfee55680ccbd3a3bd1b46e4b0a1226710021d6fccf`.
This fingerprints the private CSV, not the still-unwritten evaluation manifest.

Lookup: prefer a published catalogue secondary phase with positive width and
documented time convention. Otherwise require secondary epochs in at least two
distinct early sectors and one strictly later validation sector. Select the
earliest two available sectors for training and the next for validation from
metadata before opening flux. All remaining later sectors are evaluation only.
No evaluation light may determine a clock, width, threshold or selection.

The secondary fitter is NOT implemented yet. Before any flux read, its exact
code and parameters, cadence coverage requirements, uncertainty calculation,
primary exclusion, alias/ambiguity rejection, and catalogue precedence must be
added here and committed. Do not treat the epoch-contract fixture as a fitter.
The contract requires all training epochs to agree at a circular mean phase
within min(W/4, 0.5 h), including three times their timing uncertainty. W is the
median training width in days. The independent later epoch must satisfy the same
limit including its uncertainty. Duplicate visits, nonfinite values, uncertain
clocks, absent secondaries or failed validation retain the stock 0.5 fallback.
Both arms use the identical saved lookup; no arm-specific fitting.

The gate runner and injection design also require a pre-flux committed addendum:
physical crossing generator and seeds, amplitudes, durations, counts, matching,
product precedence, exact unchanged detector hashes, and file/visit manifest.
Inject at raw loaded flux before masks, windows and detrending. Include both
regained 0.5 exposure and newly masked true-secondary exposure; include uniform
phase plants and clean controls. Do not quote selected restored slots as total
sensitivity. Run stock and lookup masks with all other code unchanged.

Report recovery gained and lost, baseline/candidate phase exposure, native and
upside-down alarms at raw and final tier, per anonymous star and pooled. Use
paired star bootstrap with 10,000 draws and seed 410190, equal weight per star;
retain all 20 selected stars in coverage accounting. Report period bins with
edges 5, 10, 14, 20, 27.4 days, brightness, product and era; no post-result bins.
Freeze exact brightness/product/era definitions with the runner addendum.

Kill if net planted-dip gain is nonpositive or either native or upside-down
alarm count rises at the unchanged threshold, or the paired 95% interval for
extra clean out-of-eclipse removed exposure is wholly positive. ADOPT requires
positive lower 95% bound on recovery gain and no alarm increase or demonstrated
clean-exposure harm. Otherwise NOT CLEAR. Missing coverage is NOT CLEAR, never
an adoption. This is a pilot, not a replacement for the T156 adoption bench.

Stage3 guards are a separate experiment: stock, mask-only, guards-only and both
must be labelled separately, never pooled to rescue a failed mask gate. Their
runner and matching contract are not implemented in this preparation.
