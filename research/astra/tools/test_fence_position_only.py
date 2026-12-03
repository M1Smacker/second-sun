"""FIX 108 (Claude 3 Dec 2026): a row with no Gaia id blocks all design rows unless hand-listed as position-only, and a listed row still takes the 3 arcsec position test."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fence_catalog_check import assess, Row
co = {1: "design", 2: "B", 3: "design"}
md = {1: Row(1, 10.0, 10.0, "11", "11"), 2: Row(2, 20.0, -5.0), 3: Row(3, 30.0, 0.0, "33", "")}
r = assess(co, md)
assert r.unresolved == (2,) and r.unsafe_design == {1, 3}, r
r = assess(co, md, frozenset({2}))
assert r.unresolved == () and r.unsafe_design == frozenset(), r
md[3] = Row(3, 20.0, -5.0 + 2.0 / 3600, "33", "")      # design row 2 arcsec from the listed Fence B row
r = assess(co, md, frozenset({2}))
assert r.unsafe_design == {3} and r.collisions[0][:2] == (2, 3), r
print("PASS: position-only rows resolve the gap and still take the 3 arcsec test")
