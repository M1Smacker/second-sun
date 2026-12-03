"""Metadata-only physical-fence preflight. Reads only the two named CSV files.

Exit 0 = complete, no cross-fence identity collisions; 1 = requires adjudication
(known collision or explicit deny); 2 = incomplete or malformed metadata.
This is not the run-time authorization or log checker. Never opens photometry.
"""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
import io
from math import atan2, cos, isfinite, pi, radians, sin
import re

PINNED = {"A": 549, "B": 803, "design": 704}
DENY = frozenset({1883519478})
LIMIT_ARCSEC = 3.0
EPS = 1e-8                    # arcsec; conservative numerical boundary
ICRS_DEG = pi / 180.0

@dataclass(frozen=True)
class Row:
    tic: int
    ra: float
    dec: float
    dr2: str = ""
    dr3: str = ""

@dataclass(frozen=True)
class Assessment:
    collisions: tuple
    unsafe_design: frozenset
    unresolved: tuple
    blends_not_tested: bool = True

def decimal_id(s, *, missing=False):
    s = str(s or "").strip()
    if missing and s.lower() in {"", "0", "null", "none", "nan", "--"}:
        return ""
    if re.fullmatch(r"[1-9][0-9]*", s) is None or int(s) >= 2**63:
        raise ValueError("non-canonical decimal identity; never round a Gaia ID through float")
    return s

def data_rows(raw, required):
    text = raw.decode("utf-8-sig")
    f = csv.DictReader(io.StringIO("\n".join(
        line for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")
    )))
    if not f.fieldnames or len(set(f.fieldnames)) != len(f.fieldnames) or not set(required) <= set(f.fieldnames):
        raise ValueError("missing or duplicate CSV headers")
    for record in f:
        if None in record or any(record[k] is None for k in required):
            raise ValueError("broken CSV record")
        yield record

def load_cohorts(raw, expected=PINNED):
    out = {}
    for r in data_rows(raw, ("tic", "list", "design_seen")):
        tic = int(decimal_id(r["tic"]))
        partition = r["list"].strip()
        seen = r["design_seen"].strip()
        if partition == "g1":
            key = "A"
        elif partition in {"g2", "g3"} and seen in {"0", "1"}:
            key = "B" if seen == "0" else "design"
        else:
            raise ValueError("unexpected cohort")
        if tic in out and out[tic] != key:
            raise ValueError("one TIC has conflicting fence memberships")
        # r1 has one row per (TIC, period), not always one row per TIC.
        out[tic] = key
    if Counter(out.values()) != expected:
        raise ValueError(f"cohort counts differ from the freeze ({dict(Counter(out.values()))})")
    return out

def load_metadata(raw):
    out = {}
    for r in data_rows(raw, ("tic", "ra_deg", "dec_deg", "gaia_dr2", "gaia_dr3")):
        tic = int(decimal_id(r["tic"]))
        if tic in out:
            raise ValueError("duplicate catalogue TIC")
        ra, dec = float(r["ra_deg"]), float(r["dec_deg"])
        if not (isfinite(ra) and isfinite(dec) and 0 <= ra < 360 and -90 <= dec <= 90):
            raise ValueError("catalogue position missing or out of range")
        out[tic] = Row(tic, ra, dec, decimal_id(r["gaia_dr2"], missing=True),
                        decimal_id(r["gaia_dr3"], missing=True))
    return out

def separation_arcsec(a, b):
    """Haversine, small-angle stable and RA-wrap safe."""
    lon, lat, x, y = map(radians, (a.ra, a.dec, b.ra, b.dec))
    h = min(1.0, max(0.0, sin((lat-y)/2)**2 + cos(lat)*cos(y)*sin((lon-x)/2)**2))
    return 2 * atan2(h**0.5, (1-h)**0.5) / ICRS_DEG * 3600

def assess(cohorts, metadata, position_only=frozenset()):
    """Complete sky-pair and alias check, including within-fence pairs.

    IDs are release-specific strings. Transitive components are allowed only
    through actual rows (a row carrying both IDs bridges those releases).
    Position matches are pairwise; never merge a close chain into one source.
    If any frozen row is missing a position or Gaia identity, no design target
    is granted on this snapshot. This is deliberately conservative.
    position_only: TICs reviewed by hand as having no single Gaia id (close double
    or too bright for Gaia); they still take the 3 arcsec position test.
    """
    unresolved = sorted((set(cohorts) ^ set(metadata)) |
                        {i for i,r in metadata.items() if not r.dr2 and not r.dr3 and i not in position_only})
    deny = (set(cohorts) & DENY)
    identity = defaultdict(set)
    pairs = defaultdict(set)
    common = set(cohorts) & set(metadata)
    for i in sorted(common):
        r = metadata[i]
        for rel, gid in (("gaia_dr2", r.dr2), ("gaia_dr3", r.dr3)):
            if not gid:
                continue
            for j in identity[(rel, gid)]:
                pairs[(j, i)].add(rel)
            identity[(rel, gid)].add(i)

    # Identity union for DR2<->DR3 bridge chains backed by catalogue rows.
    owner = {i:i for i in common}
    def root(i):
        while owner[i] != i:
            owner[i] = owner[owner[i]]
            i = owner[i]
        return i
    for a,b in list(pairs):
        owner[root(a)] = root(b)
    clusters = defaultdict(list)
    for i in sorted(common):
        clusters[root(i)].append(i)
    for c in clusters.values():
        for k,i in enumerate(c):
            for j in c[k+1:]:
                if (i,j) not in pairs:
                    pairs[i,j].add("gaia_bridge_chain")

    rows = sorted((metadata[i] for i in common), key=lambda r: r.dec)
    ds = [r.dec for r in rows]
    reach = (LIMIT_ARCSEC+EPS)/3600
    for n,r in enumerate(rows):
        stop = bisect_right(ds, r.dec+reach, lo=n+1)
        for z in rows[n+1:stop]:
            if separation_arcsec(r,z) <= LIMIT_ARCSEC+EPS:
                pairs[tuple(sorted((r.tic,z.tic)))].add("coordinate")

    out = []
    unsafe = {i for i in deny if cohorts[i] == "design"}
    for (a,b), reasons in sorted(pairs.items()):
        l,h = cohorts[a], cohorts[b]
        if l == "design" and (h != "design" or b in deny):
            unsafe.add(a)
        if h == "design" and (l != "design" or a in deny):
            unsafe.add(b)
        out.append((a,b,l,h,separation_arcsec(metadata[a],metadata[b]),tuple(sorted(reasons))))
    if unresolved:
        unsafe.update(i for i,c in cohorts.items() if c == "design")
    return Assessment(tuple(out), frozenset(unsafe), tuple(unresolved))

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--targets", required=True)
    p.add_argument("--catalog", required=True)
    p.add_argument("--catalog-sha256", required=True,
                   help="expected byte SHA-256 from independently approved catalogue receipt")
    p.add_argument("--show-pairs", action="store_true", help="print metadata IDs; only in approved output")
    p.add_argument("--position-only", help="CSV tic,reason: hand-reviewed rows with no single Gaia id (FIX 108, Claude 3 Dec 2026)")
    a = p.parse_args(argv)
    try:
        with open(a.targets, "rb") as f: traw=f.read()
        with open(a.catalog, "rb") as f: mraw=f.read()
        got = sha256(mraw).hexdigest()
        if got != a.catalog_sha256.lower():
            raise ValueError("catalogue digest mismatch")
        co = load_cohorts(traw)
        ca = load_metadata(mraw)
        po = frozenset()
        if a.position_only:
            with open(a.position_only, "rb") as f:
                po = frozenset(int(decimal_id(r["tic"])) for r in data_rows(f.read(), ("tic", "reason")) if r["reason"].strip())
            if not po <= set(ca):
                raise ValueError("position-only TIC missing from catalogue")
        result = assess(co,ca,po)
    except (OSError, UnicodeError, ValueError, csv.Error) as e:
        print("BLOCKED: invalid catalogue inputs:", e)
        return 2

    cross = sum(k!=l for _,_,k,l,_,_ in result.collisions)
    print(f"catalog SHA-256 {got}; targets SHA-256 {sha256(traw).hexdigest()}")
    print(f"cohorts {dict(Counter(co.values()))}; metadata rows {len(ca)}; collisions "
          f"{len(result.collisions)} ({cross} cross-cohort); blocked design "
          f"{len(result.unsafe_design)}; metadata gaps {len(result.unresolved)}")
    if a.show_pairs:
        for i,j,ci,cj,sep,rs in result.collisions:
            print(f"{i} {j} {ci}/{cj} {sep:.9f} arcsec {'+'.join(rs)}")
    if result.unresolved:
        print("BLOCKED: incomplete identities; do not use this catalogue to authorize design light")
        return 2
    if cross or result.unsafe_design:
        print("NEEDS ADJUDICATION: physical collision or denylist; no freeze promotion")
        return 1
    print("PHYSICAL FENCE PREFLIGHT PASS (not pixel-blend clearance or runtime authorization)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
