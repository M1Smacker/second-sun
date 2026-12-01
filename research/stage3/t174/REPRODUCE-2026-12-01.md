# T174: can the items be made again? (Claude, 1 Dec 2026)

**First check, 7:36 pm (`reproduce_items.py`): STOP.** It matched 116 of 122 planted planets in upside-down light, 243 of 303 upside-down fakes and 122 of 128 planted planets in normal light. Those three passed. It matched only **543 of 850 real held dips (63.9%), under the 80% limit.** That result stays.

**Cause, CONFIRMED by totals for the untouched items:** Petrova also finds dips in SAP light. The check opened only standard light, so none of the 364 untouched SAP items (307 real and 57 upside-down) could match. In standard light, it matched 543 of 543 real items and 243 of 246 fakes. The notes show 3 cases with an event at the right time, but a different length or strength. The 6 planted items missing from each planted kind were not split by type of light here.

**Second check (`reproduce_items_2.py`):** it opens SAP items with Petrova's own SAP loader. The match rule and the 80% limit are the same, and they now apply to each type of light as well. They are committed before it runs. If it passes, only matched items can be chosen. (Its first launch found no script, because the edit that makes it had failed. Nothing ran.)
