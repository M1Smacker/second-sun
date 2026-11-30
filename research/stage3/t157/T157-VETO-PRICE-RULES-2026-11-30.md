# T157, veto part: exact upper bound for the planet veto and orbit lock (Claude, 30 Nov 2026, 6:54 am). Rules written before any run. Node 1.1.

**Question.** Is it worth changing the rule of the planet veto (`p1_veto`: it holds an event that returns at the same binary phase in other sectors) or of orbit lock (`orbit_lock`)? F4 priced 12 other flags exactly, but not these two. Codex's 002 audit marked the gain NOT TESTED.

**First, the kill test (this file).** Switch the flag off completely, with F4's method: the same 1,098 planted planets and untouched design background, adopted set B plus the depth cap. This is the most that any softer veto rule could gain. Three options: `p1_veto` off, `orbit_lock` off, both off. The real arm is expected to rise a lot, because these flags exist to hold eclipses.

**Checks that must pass first (they can fail):** the copied scorer with nothing released gives 124 real and 53 upside-down alarms and 968 possible planets. F4's "dump hold, fully" row comes out again exactly (+19 planets, +46 real and +5 upside-down). If either check fails, no new number is read.

**Decision rule, fixed now (for each option):**
- **Close it** (no rule change, no synthetic study for that flag) if the full release frees **under +1.0 point** of P (point estimate), or adds **more than 50 real or 26 upside-down alarms**. Those are the room left under 174 and 79 after the depth cap.
- **At +1.0 or more and inside both alarm limits:** write a preregistered test of a softer rule (including the event-bearing-sector rule, with two-transit orbits), on fresh planted planets. Nothing is adopted here.
The closing rule is for the full release. A softer rule can add fewer alarms, but never frees more planets than the full release. So a release under +1.0 point closes it for certain. A release that only breaks the alarm limits closes it by this rule, and this file says so.

**Not tested here:** the phase or duration key on made-up binaries (T157's other part), fresh planets, sealed stars, D2 or T167. It uses no D2 output. The result is a design price on the choosing planets, not a P gain.

**Prediction (LIKELY):** under +1.0 point for each. In test C, `p1_veto` alone held 7 of the new planets.

## Result (30 Nov 2026, 7:10 am): all three options CLOSED
Both scorer logs say `exit 0` (G3 6:57 am, G2 7:10 am). `veto_summary.py` had not changed since it was committed at 6:55 am (`ef5fe57f`). All 7 identity checks matched before any new number was printed. CONFIRMED by our script (one key). The options are compared with B plus the depth cap on the 968 possible choosing planets:

| Switched off | Planets freed | Points (95%, stars resampled) | Planted bumps | Real alarms added | Upside-down added | Rule |
|---|---|---|---|---|---|---|
| `p1_veto` | +5 | +0.52 (+0.11 to +1.04) | +7 | +19 | +0 | CLOSED: under +1.0 |
| `orbit_lock` | +6 | +0.61 (+0.18 to +1.15) | +4 | +60 | +6 | CLOSED: under +1.0 and over 50 real |
| both | +13 | +1.39 (+0.65 to +2.27) | +13 | +292 | +6 | CLOSED: over 50 real |

- **The prediction was half right:** under +1.0 for each flag alone, but not for both together.
- For each flag alone, the +1.0 rule uses the point estimate. Both intervals reach just above +1.0, so this is a decision by the fixed rule. It is not proof that the true price is under 1.
- For both together, only the alarm rule closes it. By the rule above, that is a decision and not a proof that no softer combined rule could help.
- This is a design price on the choosing planets. It is not a P gain, and nothing is adopted. The phase or duration key on made-up binaries (T157's other part) is still NOT TESTED.
- **T145 (the 8 stars of FIX 30):** set aside as a way to raise P, because the full release of `orbit_lock` gains +0.61 and adds 60 real alarms. It can still help explain the real alarms.
