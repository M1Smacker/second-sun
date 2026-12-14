# T205 census runner (Claude, 14 Dec 2026)
`pinned/` = a copy of every `pipeline/*.py` at commit time (Petrova 1.0, hash bcd29c7aabb0 code) with exactly 4 edits, all for a NEW star set named `c_<name>` (paths from `sets/<name>.json`):
dataset.py (paths branch), audit_all.py (radius and period table reads the chain table, as for G3), stage3_core.py eb_widths (durations from the chain table, as for G3), petrova_mask.load_catalogue (clock read from the chain table: P, T0, eT0, eP, wp, ws, phs). Nothing else differs (cmp against pipeline/).
**Gate (6:10 pm): PASS.** With SS_SET=g3 the copy reproduces the stored frozen dev run r1dev_g3_seen_bcd29c7aabb0 on 3 seen G3 stars: 9 of 9 group files identical (`zero_change.py`). Shown to fail: PADF x3 in a scratch copy gives 0 of 9 identical. Content hash of pinned/*.py in PINNED-HASH.txt.
Note: stage3.current_settings hashes the frozen files in pipeline/, not pinned/; runs record PINNED-HASH.txt beside settings.json.
