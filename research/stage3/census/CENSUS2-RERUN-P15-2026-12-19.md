# Census 2 rerun on Petrova 1.5, checked 19 Dec 2026, 9:18 pm (after Ahmed's power cut)
- Chain finished before the blackout: C2R_DONE, all 52 batches (101 to 152) have new readouts; all 52 leads CSVs read cleanly.
- Ten batch logs show `KeyError: 'SPOC'` in audit_all_summary.py (noise summary printed after the search, crashes when a batch has no SPOC star). Search results unaffected; the first pass had the same crash. Cosmetic, FIX item.
- Real tier-1 events: 359 before (1.3) to 72 now (1.5), down 80%. Upside-down tier-1: 68 to 52, down 24%. Real fell much faster than upside-down: the new rules remove mostly real-light false alarms.
- 72 events sit on 53 stars: 27 already closed in earlier lead notes, 26 never checked.
- Of the 26: 4 are closed on size even with no dilution (73248090 36 Re, 82807253 28, 306048396 36, 342075490 26). 22 stars left to check (literature, then pixels), about 3 to 4 points. Waits on cap (weekly 53% at 9:18 pm, cap 50%).
