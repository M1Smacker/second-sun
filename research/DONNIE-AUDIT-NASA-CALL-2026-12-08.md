# Audit: Donnie's NASA TESS-SPOC call packet (8 Dec 2026, 12:45 pm)

Verdict: the packet is clean and correct as a list, but weak for our science. Read in full: Donnie's report, the saved draft, the justification txt, summary.json, validation.json, sector coverage and footprint checks; NASA notice page (re-read live 8 Dec); Martin, Mazeh and Fabrycky 2015 (arXiv 1505.05749, HTML read through section 5.3).

## Checked by script (CONFIRMED)
- `NASA-TESS-SUBMIT.csv`: header `TIC`, 250 rows, 250 unique, digits only, sha256 b0830841... (unchanged since 5 Dec). Row order equals the rank column.
- Zero overlap with r1_targets (2,056), K hosts `data/astra/045/hosts.json` (696), the 135 fresh hosts.
- Binary periods of the 250: 91 below 5 d, 154 from 5 to 7 d, 5 at 7 d or more (3 at 10 d or more). 87 at Tmag 12 or brighter.
- NASA notice (live): deadline still December 15, 2026; ranked list plus brief justification; lists valid three years.

## The weakness (CONFIRMED from the source)
Martin, Mazeh and Fabrycky 2015: all Kepler circumbinary planets orbit binaries of 7.4 to 40 d, while the catalogue median is 2.7 d; Armstrong et al. 2014 found planets "significantly rarer around binaries of periods between 5 and 10 d". TESS planets TOI-1338 (14.6 d) fit the same pattern. 245 of our 250 are below 7 d, so the list asks for light where circumbinary planets are known to be rare. Donnie said so himself: the bright long-period binaries were all removed because they are already our own hosts.

## The message
Accurate except one phrase: "planets that pass in front of one of the stars in an eclipsing binary" should say planets orbiting both stars. The saved draft version already says "planets orbiting pairs of stars". No number in it is wrong.

## Roman (Donnie's note, checked on the NASA forum page)
Forum #23 is 1 to 3 pm Eastern on 8 Dec = 9 to 11 pm Kuwait; data open at noon Eastern = 8 pm Kuwait; last talk Tom Barclay on recommended datasets; call-in details come by joining the roman-news mailing list by email. CONFIRMED. The STScI curated-list link was not checked.

## Decision for Ahmed
Submit as is (cheap, small value), or have Donnie rebuild a list of binaries of 7 d or more, our own hosts allowed (a nomination opens no light, so blind fences are untouched).

## Outcome (12:51 pm)
Ahmed: 'You will rebuild it.' Claude rebuilt the list: research/nasa-call/SUBMIT-v2.md, CSV data/nasa-call-rebuild-2026-12-08/NASA-TESS-SUBMIT-v2.csv (250 stars, 7 to 40 d, Tmag 12 or brighter).
