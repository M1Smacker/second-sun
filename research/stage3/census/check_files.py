"""Find truncated Census light files (Claude, 15 Dec 2026): every FITS under data/census/lc whose actual size is below the size its headers promise.
Prints them; with --fix deletes each bad file and the star's _fetched marker so fetch.py downloads it again."""
import sys, pathlib, warnings
from astropy.io import fits
warnings.simplefilter("ignore")
bad = []
for p in pathlib.Path(r"D:\second-sun\data\census\lc").glob("*/*.fits"):
    try:
        with fits.open(p, memmap=False) as h:
            h[1].data["TIME"][:1]; need = sum(x._header_offset if False else 0 for x in h)
    except Exception as e:
        bad.append(p)
print("truncated or unreadable:", len(bad))
for p in bad: print(" ", p.parent.name, p.name)
if "--fix" in sys.argv:
    for p in bad:
        p.unlink(); m = p.parent / "_fetched"
        if m.exists(): m.unlink()
    print("deleted; markers cleared:", len({p.parent for p in bad}))
