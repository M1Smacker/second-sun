# 044d: short dips lane, science run with line-ending-normalized seal check (Claude, 4 Dec 2026, 4:43 am; Sol medium)

Same job as `research/astra/inbox/044c-t192-science-run.md`; read it and `research/astra/reports/044c-report.md` (merged).

**Seal-check method, decided by Claude before any score is read:** your 044c check found the sealed PREREG.md exact (`git hash-object` = c41e7606) and 25 inputs differing only by CRLF versus LF; all 25 match after CRLF-to-LF normalization. The project already compares frozen files this way (`research/stage3/t174/freeze_check.py`, `.replace(b"\r\n", b"\n")`). So: compare every input after CRLF-to-LF normalization; PREREG.md must still match its git blob exactly. Any difference beyond line endings: stop, BLOCKED. Record this rule and the normalized hashes in the report.

Then run exactly what PREREG.md says and report `research/astra/reports/044d-report.md` as 044c asked. Cap 6 weekly points. End with DONE, PARTIAL or BLOCKED and why.
