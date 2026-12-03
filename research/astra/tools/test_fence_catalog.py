"""No science files. Run with stock Python -B. Optional --legacy is deliberately red."""
import argparse
import ast
import collections
from datetime import datetime
from pathlib import Path
import re
from fence_catalog_check import assess, Row, load_metadata, load_cohorts

DEV = 1883519478
BLIND = 424719589
KNOWN = {DEV:"design", BLIND:"B"}
coords = dict(ra=294.67159650139, dec=54.9737894621676, dr2="2138551219835016320")
META = {i:Row(i,**coords) for i in KNOWN}
REPO = Path(r"D:\second-sun")
SOURCE = REPO / "research" / "astra" / "tools" / "fence_check.py"

def legacy():
    """Extract only production fence and scanner. Supply synthetic action generator.
    The scanner's _records function is NOT compiled or executed; no real histories.
    """
    import pandas as pd
    src=ast.parse(SOURCE.read_text(encoding="utf-8"))
    names={"fences","scan_sessions"}
    keep=[n for n in src.body if
          (isinstance(n,ast.FunctionDef) and n.name in names) or
          (isinstance(n,ast.Assign) and any(isinstance(k,ast.Name) and k.id=="ALLOW"
                                             for k in n.targets))]
    assert {n.name for n in keep if isinstance(n,ast.FunctionDef)}==names
    actions=[f"read-star --tic {DEV}"]
    ns=dict(ROOT=REPO, pd=pd, Path=Path, collections=collections,
            NUM=re.compile(r"(?<![\d.])(\d{6,10})(?![\d.])"),
            SEARCH_CMD=re.compile(r"nevermatches123"), FORBIDDEN_PATH=re.compile(r"nevermatches123"),
            FORBIDDEN_CMD=re.compile(r"nevermatches123"),
            _records=lambda *a: iter((x,x) for x in actions))
    exec(compile(ast.Module(body=keep, type_ignores=[]), "isolated-production-fence", "exec"),ns)
    a,b,_=ns["fences"]()
    assert BLIND in b and DEV not in a|b
    when=datetime(2026,12,3)
    hits=ns["scan_sessions"](None,when,a,b)
    actions[:]=[f"read-star --tic {BLIND}"]
    control=ns["scan_sessions"](None,when,a,b)["records with a FENCE B id"]
    assert control==1, "positive control: literal sealed TIC must be detected"
    print("legacy positive control: literal sealed TIC Fence B hits=1",flush=True)
    print(f"legacy: actual fences + scan_sessions, 1 synthetic record naming the design alias; "
          f"Fence B hits={hits['records with a FENCE B id']}",flush=True)
    # The old checker ought to block the alias if its identity were covered.
    assert hits["records with a FENCE B id"]==1, "FIX108: literal TIC checker let Fence B alias through"

def patched():
    r=assess(KNOWN,META)
    assert DEV in r.unsafe_design
    assert r.collisions == ((BLIND,DEV,"B","design",0.0,("coordinate","gaia_dr2")),)
    print("patched: known physical twin blocked; 0.0 arcsec and same Gaia DR2")
    def x(a,b,g2="",g3="",d2="",d3="",co="A"):
        return assess({1:"design",2:co},{1:Row(1,a,0,g2,g3),2:Row(2,b,0,d2,d3)})
    assert 1 in x(359.99999,0.00001,"12","","34","").unsafe_design
    assert 1 in x(0,3/3600,"12","","34","").unsafe_design
    assert not x(0,3.001/3600,"12","","34","").unsafe_design
    assert 1 in x(0,180,"12","","12","").unsafe_design
    assert 1 in x(0,180,"","120","","120").unsafe_design
    assert not x(0,180,"12","","","12").unsafe_design
    assert x(0,180,"12","","","").unresolved==(2,)
    assert 1 in x(0,180,"12","","","").unsafe_design
    assert assess({1:"design",2:"B"},{1:Row(1,10,0,"12")}).unsafe_design=={1}
    assert assess({DEV:"design"},{DEV:Row(DEV,10,0,"12")}).unsafe_design=={DEV}
    r=assess({1:"design",2:"design",3:"B"},{
        1:Row(1,0,80,"21"),2:Row(2,90,80,"21","41"),3:Row(3,180,80,"","41")})
    assert r.unsafe_design=={1,2}
    assert (1,3,"design","B") in {v[:4] for v in r.collisions}
    cases=[
        "tic,ra_deg,dec_deg,gaia_dr2,gaia_dr3\n1,nan,0,2,3\n",
        "tic,ra_deg,dec_deg,gaia_dr2,gaia_dr3\n1,1,0,2.138551219835016e18,3\n",
        "tic,ra_deg,dec_deg,gaia_dr2,gaia_dr3\n1,1,0,2,3\n1,2,0,3,4\n",
    ]
    for fixture in cases:
        try: load_metadata(fixture.encode("utf-8"))
        except ValueError: pass
        else: raise AssertionError("bad catalogue accepted")
    repeat=b"tic,list,design_seen,p_bin_d\n1,g1,0,7\n1,g1,0,17\n"
    assert load_cohorts(repeat, {"A":1})=={1:"A"}
    try: load_cohorts(repeat+b"1,g2,1,7\n", {"A":1})
    except ValueError as e: assert "conflicting fence" in str(e)
    else: raise AssertionError("mixed-membership TIC must block, not overwrite the fence")
    print("PASS: alias, sky wrap, inclusive boundary, release namespace, incomplete snapshot, "
          "explicit deny, bridge chain, invalid-input, and repeated-TIC membership controls")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--legacy",action="store_true")
    if p.parse_args().legacy:legacy()
    else:patched()
