# Donnie 068 A3 audit: Petrova 1.8 recovery challenge (Claude, 20 Dec 2026, 11:25 pm)

Plain verdict: careful, honest, no official gain yet. About 10 ideas tested on design light; best full-stage results: gap-edge rule +5 of 18 targeted plants (fits at most 2.6% of placements, report-only: shared detector artifacts pass it), robust box score 6/20 = 6/20 at full stage (rejected), competing-model test +3 to +4 per about 50 pre-tier (full replay running). Several rejected for adding 4 to 15 alarms. One harness run invalid (zero curves), caught and redone by Donnie. Official net count: 0. Claude's estimate: +101 very unlikely, +50 unlikely, about +5 to +20 realistic.

---
# Task 068 A3 — Recovery challenge against frozen Petrova 1.8 (ongoing)

Ahmed asked for +101 net extra planted planets reaching Tier 1 on a like-for-like benchmark, or +50 if the primary goal proved out of reach, with no more than **three gross new normal-light false alarms**. Inverted alerts reported separately. Nothing above the cap is eligible for adoption. Frozen stock: 1.8 commit 654406df. Official untouched result not run here; **zero verified official net gain**. No change to live Petrova and no Census 3 hunt.

## Main development result

A narrow rule removes a sole gap-edge hold only when both reduction products cover the dip and shoulders, the second contributes valid evidence, the traces are not exact duplicates, and available pointing/background telemetry remains stable. It does not remove momentum-dump, mirror, post-gap ramp or other Tier 2 holds. Same 18 targeted 4h/6000 ppm design plants:

- Preliminary shadow: 0/18 stock, 8/18 copy; later found that this shadow omitted real shape/ramp measurements. Superseded.
- Shape-restored PDCSAP shadow: 0/18 stock, 5/18 copy.
- Full frozen duration grid through 20h, measured shape/ramp, SAP twins, fill-free PDC, common-event check and OAE: **0/18 vs 5/18**, +5 net, zero new unplanted alerts in both signs. One visit per star; not an official independent benchmark.
- 52 separately selected natural development controls: no gap annotation changed and one alert per sign, unchanged. Separate named uncertainty: simulated settling, broad well, and skewed rebound were planted as shared instrumental flux disturbances; each family still passed the gap/shape/ramp subset at 4/18 normal placements. That is not an observed real false-alarm tally. It establishes a failure mechanism when reductions share detector effects, so keep this report-only pending separate spatial evidence. No matching existing Task 048 pixel receipt was found for the 18 trial scenes.
- Geometric frequency: at most 2.55%, 1.45%, and 0.40% of uniformly drawn 4h, 6h, and 8h timing placements, respectively, met the paired-product gap+shoulder check in a 509-visit design sample biased toward pairs. These fractions are before detector/telemetry/remaining-tier checks, not a forecast of the official score. The targeted +5 cannot be extrapolated to +50 or +101.

## Other decisions

- Coherent near-threshold scoring using two reductions added +2 native pre-tier picks but +15 gross native alerts; tested ingress shape +5 pre-tier but +10 gross native alerts. Not adoption candidates.
- Separate local trend excluding the tested dip: +1 at 3000 ppm in a 30-visit check, no change at the brighter depths. The distinct local-noise normalization added no plants (one new native alert). Duration-balanced product routing was unchanged in 53 usable visits, and even the optimistic alternate-product upper bound added zero native plants there. Greedy merge concealed only one nearby normal event across 178 reused-depth trials; no blanket merge relaxation.
- Held-orbit sinusoidal subtraction passed its prediction gate in 14/46 short-period design visits and offered small pre-tier gains at reused depths, but the actual 12-star Stage 2/3+shape replay was 1/12 vs 1/12. Rejected as a recovery lever on current evidence. No clock was re-fit; the 33/22-day task remains paused.
- [Davies et al., mono-cbp](https://academic.oup.com/mnras/article/548/4/stag743/8660349) uses consistency across biweight windows as part of a larger search/vet process and documents losses for shallow long signals. Our independent two-window variant sampled at 6.5h, using two fixed windows chosen before check: zero added plants, four added normal background alerts and one inverted in 46 usable design-check visits. Do not adopt or treat this as a reproduction of mono-cbp.
- [Oddo et al.](https://arxiv.org/html/2610.22625v1#S3.SS2) use binary motion to predict a characteristic duration given their sample's measured physical parameters. A coarse assumption-only sensitivity exercise for our heterogeneous roster had broad widths even in an idealized circular model. Do not narrow Petrova's search grid on that basis or assume known mass/impact. Keep physical observability and implementation efficiency separate.

## Ongoing

Uniform full-grid loss ledger, independently illuminated same-CCD reference-star correction, and final exact A2 download audit. These use the authorized design scope only, not Fence A/B, known-planet exposures, exam truth, or the untouched official evaluation. Machine jobs and memory/CPU limits continue independently of active analysis. Existing Task 068/L23 report is separate.

## Independent controls status

Same-CCD reference-correction: 3/3 comparison groups usable, 0 passed the pre-set held noise improvement gate. Camera-wide correction: 28 usable, 0 passed. Both lanes abstained before any plant score. No evidence this reference pool improves the recovery challenge.


## Uniform stock audit and follow-up

With an uninformed timing placement per star on 26 newly sampled cleared design visits (full duration grid, measured shape, SAP and PDC), stock had 4 Tier 1, 10 Tier 2, 5 unsupported raw windows, 3 lost during preparation/masking, 3 below SNR 5 or unscoreable, and one alternate-only event. Tier-2 holds overlap. A high-coverage common-positive-shoulder interpretation for the step check rescued none. Excluding only independently instrument-flagged or multiply evidenced binary events from the repeater tally rescued none and added one normal alert. Excluding hard instrument-only OAE rivals rescued none and added no alerts. Do not loosen any of these global guards. The proposed within-eclipse even/odd-profile test found no authorized, sufficiently short-period targets with the needed same-visit orbit count; no empirical result from that branch.

Tightening the gap witness to approximately one-hour matching for 4h dips and a 0.5-to-2 depth agreement did not improve rejection of the deliberately shared normal-light artifacts. This confirms the mode is corroboration, not independent origin evidence.

## New extraction candidate, not yet Tier 1

The pre-tier robust box score (within-window winsorization, both core halves dim, consistent flanks) had Stock → copy counts of 25→27 (3000 ppm), 29→34 (4500 ppm), and 30→35 (6000 ppm), in 46 scenes at repeated depths. No new control alerts in either sign on that check. Do not add the gains as independent worlds; no Tier 1 credit. Its held-segment AR1 alternative added no plants and four normal warnings in 45 controls; reject that AR1 version.

Two checks are now running rather than tuning the observed cases: an independent 20-visit exact full-grid Stage 2/3+SAP benchmark using the pre-set robust cutoff, and a nonoverlapping, exposure-integrated limb-darkened/grazing light-profile test with the same cutoff. No access to the reserve, sealed positives, or Census 3 flux.


## Robust extraction: independent profiles and natural controls

The previously frozen score threshold was applied without tuning to a disjoint 48-host design roster, of which 42 supplied usable visits. Exposure-integrated quadratic limb-darkening with ordinary and near-grazing chords: native 23→27 at 3,000 ppm, 29→31 at 4,500 ppm, and 33→33 at 6,000 ppm. Same placements were used at the three depths; these gains do not sum as independent planets. No new alert in either sign in those 42 natural controls. Still pre-tier.

Additional disjoint natural controls: 83 usable of 87 chosen, including 26 faint. Normal counts remained 30→30 and inverted counts 29→29. No additional controls became alerts on this panel (not official false-alarm certification). The first harness run accidentally skipped the preparation binding and examined zero curves; that result is invalid and was reproduced with the same frozen roster once the harness was corrected. All 40 FITS copies in the independent exact full-stage robust replay pass the midpoint time, TDB scale and BTJD origin check. The remaining exact replay is active.


The standalone attrition audit for the 20 exact robust placements found 11 primary rows near the injected time, and nine not detected even by the pre-tier robust method on the exact prepared inputs. No candidate-only primary row was observed at that checkpoint. Do not equate the successful preliminary panel with these different inputs; the complete controls and SAP replay determine the final result. The resumed PC job retains completed raw groups.

Separate new lead for detector development (not a sky lead): metadata-only cross-scope check found 62 exact earlier approved pixel scenes with a cleared same-sector SPOC counterpart and none of the current reserve. A held-pixel experiment now compares target-preserving nuisance contrast versus the identical scene’s aperture, native/inverted and with independent controlled target/neighbor PSFs. Existing hash, scene, footprint and FITS checks remain in force; no new download.


## Exact robustness decision

The reconnect-safe robust scorer replay finished **6/20 stock vs 6/20 copy**, no added alerts in either control sign. Nine of 20 placements had no primary trigger even in the wider standalone admission, and 11 had a primary row near truth; the robust rule contributed no new primary trigger. The limited preliminary improvement is not enough to claim a practical full-stage gain. No deployment and no official credit.

The pixel development probes found too little repeatable gain: full contrast qualified just 2 of 36 approved scenes and added one 4,500-ppm pre-tier event in those two; the partial contrast independently qualified 2 of 26 and had no gain. This does not establish the hypothesized high-yield pixel method and does not release any new archive samples.

A distinct weak-dip competing-model challenger (quadratic baseline plus transit versus discontinuities, smooth well and sinusoid) showed preliminary normal-light +4/+3/+3 at the same 47 held placements across depths, with 0 new normal control alerts and +1 inverted. Do not add gains across depths. The full exact independent 24-scene replay runs as its own durable PC job. In parallel, artificial-negative and paired complementarity checks run separately. Official count remains zero.


---
## Update 5:30 am, 21 Dec (Claude)
Donnie ACTIVE all night (files changing 5:17 am). Keeper package (measured, +10/+11 on 200 design cases) frozen and under the keeper bench (Codex 068e, generation running). Newer experimental branch: 49 -> 69 on the same 200 exposed design cases (0 lost, 0 new normal alerts, 1 inverted); transfer of the earlier two-rule branch to 69 other cases: +2 with 1 new normal alert. Verdict: promising but partly fitted to the 200 (the transfer is much weaker); it needs a fresh sealed bench, not the current one. Keeper answer given to Ahmed 5:07 am (new trials in stars/sectors outside T156 and Donnie's design and reserve sets, keeper-held seed, about 2,000 trials, unplanted alarm control, rules committed first, one shot). Weighted-photometry test: 0 gain. Ahmed's research target now +50.

## Update 5:40 am, 21 Dec (Claude): Donnie's +50 note (068-A3-PLUS50-RESEARCH.md)
**How he did: careful and honest, slow progress.** Best is still +21 (49 -> 70) on the 200 design cases only, 0 lost, 0 new normal alerts, 2 inverted. He tested and REJECTED with numbers: repeat-only parity rescue (0 recovered), a blind local-sham FFI finder (17 -> 17), a timing restoration of mask-blocked misses (0 verified), two-reference noise correction (median error ratio 1.037 and 1.070, i.e. no gain). The four "too deep" rows are real physical-size guards, not a bug. **Where the remaining +29 would have to come from:** of the 131 misses, 51 are held near a primary and 80 have no nearby proposal (46 lack three windows of prepared light, 9 have no prepared primary, 18 stay below SNR 3 even at the known time). That last group is mostly unreachable by any rule change. My estimate: +50 on fresh trials is unlikely with the current light; +25 to +30 on design is plausible. Useful for us: 7 of the mask-blocked misses are limited by the clock-uncertainty band, which a refined period (FIX 161 style) narrows; worth testing in 1.9. He stayed under the 3 GiB RAM floor and left Codex alone (correct); my own jobs were the RAM pressure (research/mistakes.md, 5:31 am).

## Update 11:52 am, 21 Dec (Claude): Donnie's 10:35 am follow-up; status IDLE since 10:35
**How he did: careful, honest, no gain.** Neighbour-star regression closed (uncorrected SAP beat it: relative S/N 15.88 vs 7.66; 0 of 10 corrections beat both controls). Coarse SAP replacement: 34 -> 37 at threshold 7 but 28 normal and 26 inverted coarse alert clusters added: not usable. Gated SAP switch: 36 -> 36, closed without tuning (correct). Design best stays +21. He stopped because his next idea (independent-pixel pilot) needs new data and a go. Ahmed (11:49 am): both, 1.9 fix tests first, then the pixel pilot with Claude's help. Task 069 written (NON-STOP, active day).
