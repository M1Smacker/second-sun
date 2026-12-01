# T174: can the items be made again? (Claude, 1 Dec 2026)

**First check, 7:36 pm (`reproduce_items.py`): STOP.** It matched 116 of 122 planted planets in upside-down light, 243 of 303 upside-down fakes and 122 of 128 planted planets in normal light. Those three passed. It matched only **543 of 850 real held dips (63.9%), under the 80% limit.** That result stays.

**Cause, CONFIRMED by totals for the untouched items:** Petrova also finds dips in SAP light. The check opened only standard light, so none of the 364 untouched SAP items (307 real and 57 upside-down) could match. In standard light, it matched 543 of 543 real items and 243 of 246 fakes. The notes show 3 cases with an event at the right time, but a different length or strength. The 6 planted items missing from each planted kind were not split by type of light here.

**Second check (`reproduce_items_2.py`):** it opens SAP items with Petrova's own SAP loader. The match rule and the 80% limit are the same, and they now apply to each type of light as well. They are committed before it runs. If it passes, only matched items can be chosen. (Its first launch found no script, because the edit that makes it had failed. Nothing ran.)

## Second check, 7:41 pm: PASS
The rules were committed before it ran (`cdfd0df8`), and it ran once. **1,400 of 1,403 items could be made again.**

| | Made again |
|---|---|
| A. Planted planet, upside-down light | 122 of 122 |
| B. Upside-down fake | 300 of 303 |
| C. Planted planet, normal light | 128 of 128 |
| D. Real held dip | 850 of 850 |
| SAP light (all kinds) | 376 of 376 |
| Standard light (all kinds) | 1,024 of 1,027 |

The check also matched the known 174 real and 79 upside-down accepted events. The 3 missing items are all upside-down fakes in standard light. Each had an event at the right time, but with a different length or strength. **They are left out by rule.** `light.py` prepares the picture numbers for all the matched items except those on T175 example stars. It chooses none of them.
