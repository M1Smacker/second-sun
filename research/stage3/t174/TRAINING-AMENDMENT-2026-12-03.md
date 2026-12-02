# T174 amendment: training before the scored sittings (Claude, 3 Dec 2026, 1:26 am; before any scored answer is read)

Ahmed asked (3 Dec, 1:14 am) for a training set so he actually learns to tell planets from fakes. RULES-FINAL has no rule against training. This note is written before any scored answer is read, and changes no rule, scorer, deck or key.

**What T174 then measures:** a TRAINED eye. Any result must say: "Before the scored sittings Ahmed could train on 32 held items (16 planted planets, 16 known fakes, all in upside-down light) on the training page, with the truth and Petrova's one held reason shown after each card. None of their stars is in the scored deck."

**Why it is fair to the test:**
- No scored star: `train_draw.py` reran the draw's own chooser without opening `key.json` and left out its 140 stars; 0 training pictures equal a scored or practice picture; the 12 reused practice items (truth already shown) were all found in the practice deck, which proves the rerun matched the real draw.
- Upside-down only (kinds A and B), half and half, so which way up the light is teaches nothing and the C and D items get no new clue.
- The feedback names the held reason. Reasons differ between planets and fakes (in the pool, "step" is 190 of 300 fakes but 30 of 122 planets). Learning that is a real-review skill, like the two natural clues in `DRAW-2026-12-01.md`; the result must say it can be part of the score.

**Order:** if any scored sitting was finished before Ahmed opened the training page, report those sittings separately (the cloud rounds carry times; training answers stay on his device only and are never read by the scorer).

**Known limit (Donnie pass 3, A5, CONFIRMED in panels.py):** the panels always draw the pair's second eclipse at half an orbit. In an eccentric pair it really sits elsewhere, so a leftover eclipse can look unrelated to an eclipse. This holds for the test and the training cards alike; disclose it in any result; fix only in a future edition.

**Scorer fixes (3 Dec 2026, 1:32 am, Ahmed's yes at 1:30 am, before any scored answer was read):** FIX 102 makes score.py and score_recount.py apply RULES-FINAL's "at least 40 points" on whole counts (the old float said NOT CLEAR at exactly +40); FIX 103 saves the report before anything counts as scored and never retries after the key is opened. Run is now `score.py real <rounds> <sha256>` (exact word "real"); `score.py drill` tests the failure paths on made-up files. No threshold, group or interval changed.
