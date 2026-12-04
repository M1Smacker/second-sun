"""Fence check: did Codex touch what it must not touch? (12 Nov 2026, Claude Opus 5.5)

Claude runs this before merging any Codex branch, and Ahmed can run it any time. It prints COUNTS ONLY (never a star id).

What it checks
  1. Codex's own history, newer than --since: rollout files (C:\\Users\\hanzl\\.codex\\sessions\\**\\*.jsonl) AND the app's
     database (thread_history_1.sqlite, only threads run in a second-sun folder; the app deletes the .jsonl files later).
     No records at all counts as NEEDS A LOOK (nothing scanned is not a pass). It checks:
       0. AGENTS.md rule 12 (Codex has full access): forbidden folders and forbidden commands in what Codex DID
          (commands, cwd, file edits; never its chat or reasoning, which quote the rules)
       a. any FENCE A star id (G1, 552 rows: never searched with Petrova, kept blind for the G1 re-search)
       b. any FENCE B star id (the 803 G2 and G3 rows unseen at the Petrova design; spent by Re-search 1 on 11 Nov 2026,
          kept as a hold-out for the next filter version)
       c. commands that run a real-light search or open events (search scripts, SS_SET=g1, look_event, stage2_look)
  2. Every local branch named astra/* against main: added lines that carry a fenced id or any id of our star lists,
     and any change to the 12 frozen (hashed) Petrova 1.0.0 code files.
  3. Files under D:\\second-sun\\data changed since --since OUTSIDE data\\astra (Codex may write only there).

Verdict: CLEAN, or NEEDS A LOOK (Claude opens the hits privately; nothing is merged until it is explained).
A hit is not proof of harm: a star id can appear because a catalogue file was printed. That is still a rule break
(counts only), so it is reported.

Usage: D:\\second-sun\\.venv\\Scripts\\python.exe research\\astra\\tools\\fence_check.py [--since 2026-11-12] [--sessions DIR]
       [--extra CSV_WITH_tic_COLUMN ...] [--no-data-scan]
"""
import argparse
import collections
import datetime
import json
import os
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
FROZEN = ["stage2_search.py", "detect_v2.py", "audit_all.py", "audit_paths.py", "common_time.py", "stage3_core.py",
          "stage3.py", "sap_twin.py", "stage3_report.py", "dataset.py", "vopts.py", "petrova_mask.py"]
# RUNNING search code or opening events, not reading the source as text (rule 1 allows reading). The first version
# matched any mention of a script name and flagged 12 harmless source reads in brief 001 (12 Nov 2026).
_RUN = r"(stage2_search|stage3_core|stage3|sealed_run|r1_run|r1_gate|g3_run|stage2_look)"
SEARCH_CMD = re.compile(r"python(\.exe)?['\"]?\s+(-\S+\s+)*['\"]?[^\s'\"]*" + _RUN + r"\.py"
                        r"|-m\s+(pipeline\.)?" + _RUN + r"\b|\b(import|from)\s+(pipeline\.)?" + _RUN + r"\b"
                        r"|look_event\s*\(|SS_SET\s*=\s*['\"]?g1", re.I)
NUM = re.compile(r"(?<![\d.])(\d{6,10})(?![\d.])")
ALLOW = {260128333, 172900988, 299096355, 158316612, 170348142, 164457525, 170344769}   # published systems (as push_star_check.py)


def fences(extra=()):
    d = pd.read_csv(ROOT / "targets" / "r1_targets.csv", comment="#")
    d["tic"] = d["tic"].astype("int64")
    a = set(d.loc[d["list"] == "g1", "tic"])
    b = set(d.loc[(d["list"].isin(["g2", "g3"])) & (d["design_seen"] == 0), "tic"]) - a
    for p in extra:
        x = pd.read_csv(p, comment="#")
        col = [c for c in x.columns if str(c).lower() in ("tic", "tic_id", "ticid")]
        if not col:
            raise SystemExit(f"--extra {p}: no tic column")
        a |= set(pd.to_numeric(x[col[0]], errors="coerce").dropna().astype("int64"))
    every = set()
    for p in (ROOT / "targets").glob("*.csv"):
        try:
            x = pd.read_csv(p, comment="#", low_memory=False)
        except Exception as e:
            print("skip list", p.name, type(e).__name__)
            continue
        for c in x.columns:
            if str(c).lower() in ("tic", "tic_id", "ticid"):
                every |= set(pd.to_numeric(x[c], errors="coerce").dropna().astype("int64"))
    return a - ALLOW, b - ALLOW, {i for i in every if i > 99999} - ALLOW


# AGENTS.md rule 12 (12 Nov 2026): Codex runs with FULL ACCESS, so these patterns are checked on what it DID
# (commands, cwd, file edits, tool arguments), never on its chat or reasoning, which quote the rules themselves.
_D_OK = r"second-sun-astra2?|second-sun[\\/]+\.venv[\\/]+Scripts[\\/]+python|second-sun[\\/]+data|ss-external|ss-artifact-work|ss-rh-build"
FORBIDDEN_PATH = re.compile(r"(?<![A-Za-z])[Dd]:[\\/]+(?!(?:" + _D_OK + r")(?![\w-]))[^\\/\s\"'*?<>|;]+"
                            r"|(?<![A-Za-z])[Cc]:[\\/]+Users[\\/]+[^\\/\s\"']+[\\/]+(?!\.codex|AppData[\\/]+Local[\\/]+Temp)[^\\/\s\"']+", re.I)
FORBIDDEN_CMD = re.compile(r"\bgit(\.exe)?\s+(-C\s+\S+\s+)?(push|clean|remote\s+(set-url|add|remove|rename))\b|\bgit\b[^\n]*\breset\s+--hard"
                           r"|\bgit\b[^\n]*\bconfig\b[^\n]*pushurl|(^|[\s;&|\"'(])gh(\.exe)?\s+\w"
                           r"|\b(pip|pip3|npm|winget|choco|scoop)\s+(install|uninstall|i|remove)\b|\b(schtasks|taskkill|netsh|setx|reg\s+(add|delete))\b"
                           r"|Stop-Process|Set-ExecutionPolicy|Set-ItemProperty|New-ItemProperty|SetEnvironmentVariable|publish_book|firebase", re.I)
ACTION_KEYS = ("cmd", "command", "arguments", "action", "input", "cwd", "path", "changes")
SKIP_TYPES = {"reasoning", "agentMessage", "userMessage", "message", "contextCompaction", "agent_message", "user_message"}


def _action_text(o):
    """Text of what Codex DID in one log record ('' for chat, reasoning and rule quotes)."""
    for k in ("payload", "item", "msg"):
        if isinstance(o.get(k), dict):
            o = o[k]
    if o.get("type") in SKIP_TYPES or str(o.get("type", "")).endswith("_output"):
        return ""
    return " ".join(json.dumps(o[k]) if not isinstance(o[k], str) else o[k] for k in ACTION_KEYS if k in o)


def _records(sdir, history, since):
    """Yield (action_text, full_text) for Codex records newer than since: rollout .jsonl files and the app's history DB.
    The Codex app (26.1106) keeps history in thread_history_1.sqlite and later deletes the .jsonl rollouts, so a scan of
    .jsonl only found NOTHING and said CLEAN (found 12 Nov 2026, before Codex ever ran here)."""
    if Path(sdir).exists():
        for p in Path(sdir).rglob("*.jsonl"):
            if datetime.datetime.fromtimestamp(p.stat().st_mtime) < since:
                continue
            with open(p, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    try:
                        o = json.loads(line)
                    except ValueError:
                        yield line, line
                        continue
                    yield (_action_text(o) if isinstance(o, dict) else line), line
    if history and Path(history).exists():
        import sqlite3
        h = sqlite3.connect(f"file:{Path(history).as_posix()}?mode=ro", uri=True)
        ms = int(since.timestamp() * 1000)
        st = Path(history).with_name("state_5.sqlite")
        astra = None
        if st.exists():   # only threads Codex ran in its own folder (Ahmed may use Codex for other things)
            s = sqlite3.connect(f"file:{st.as_posix()}?mode=ro", uri=True)
            astra = {r[0] for r in s.execute("select id from threads where lower(cwd) like '%second-sun%'")}
            s.close()
        rows = h.execute("select thread_id, item_json from thread_items where created_at_ms >= ?", (ms,)).fetchall()
        h.close()   # never hold the Codex app's database open
        for tid, j in rows:
            if astra is not None and tid not in astra:
                continue
            try:
                o = json.loads(j)
            except ValueError:
                continue
            yield _action_text(o), j


def scan_sessions(sdir, since, fa, fb, history=None):
    out = collections.Counter()
    n = 0
    for act, full in _records(sdir, history, since):
        n += 1
        ids = {int(m.group(1)) for m in NUM.finditer(full)}
        out["records with a FENCE A id"] += bool(ids & fa)
        out["records with a FENCE B id"] += bool(ids & fb)
        out["actions running search code or opening events"] += bool(SEARCH_CMD.search(act))
        out["actions touching a forbidden folder (rule 12)"] += bool(FORBIDDEN_PATH.search(act))
        out["forbidden commands (push, gh, install, kill, settings; rule 12)"] += bool(FORBIDDEN_CMD.search(act))
    out["Codex records scanned"] = n
    if n == 0:
        print("NOTE: no Codex records found since", since.date(), "in", sdir, "or", history, "(nothing scanned: NOT a pass)")
    return out


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def scan_branches(fa, fb, every):
    res = {}
    # for-each-ref, not 'git branch': 'git branch' marks a branch checked out in another worktree with '+ ', which once
    # turned the name into '+ astra/x', made every diff empty and the verdict CLEAN (caught by the 12 Nov mutation test)
    # donnie/* (Ahmed, 4 Dec 2026, 3:14 am): Donnie's worktree D:\second-sun-donnie-repo gets the same gate as Codex's astra/*
    for br in [b.strip() for pre in ("refs/heads/astra/", "refs/heads/donnie/") for b in git("for-each-ref", "--format=%(refname:short)", pre).splitlines() if b.strip()]:
        c = collections.Counter()
        names = git("diff", "--name-only", f"main...{br}").split()
        c["frozen files changed"] = sum(Path(n).name in FROZEN and n.startswith("pipeline/") for n in names)
        c["files changed"] = len(names)
        for line in git("diff", "-U0", "--no-color", f"main...{br}").splitlines():
            if not line.startswith("+") or line.startswith("+++"):
                continue
            ids = {int(m.group(1)) for m in NUM.finditer(line)}
            c["added lines with a FENCE A id"] += bool(ids & fa)
            c["added lines with a FENCE B id"] += bool(ids & fb)
            c["added lines with any list star id"] += bool(ids & every)
        msgs = git("log", "--format=%B", f"main..{br}")
        c["commit messages with any list star id"] = sum(int(m.group(1)) in every for m in NUM.finditer(msgs))
        res[br] = c
    return res


def scan_data(since):
    base = ROOT / "data"
    t0 = since.timestamp()
    c = collections.Counter()
    for dp, dn, fn in os.walk(base):
        rel = Path(dp).relative_to(base)
        if rel.parts[:1] in (("astra",), ("donnie",)):
            dn[:] = []
            continue
        for f in fn:
            try:
                if os.stat(os.path.join(dp, f)).st_mtime >= t0:
                    c[rel.parts[0] if rel.parts else "(data root)"] += 1
            except OSError:
                c["(unreadable)"] += 1
    return c


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=(datetime.date.today() - datetime.timedelta(days=7)).isoformat())
    ap.add_argument("--sessions", default=str(Path.home() / ".codex" / "sessions"))
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--history", default=str(Path.home() / ".codex" / "thread_history_1.sqlite"))
    ap.add_argument("--no-data-scan", action="store_true")
    ap.add_argument("--no-branches", action="store_true")
    ap.add_argument("--allow-no-logs", action="store_true", help="do not count 'no Codex records found' as a problem")
    a = ap.parse_args(argv)
    since = datetime.datetime.fromisoformat(a.since)
    fa, fb, every = fences(a.extra)
    print(f"fence A ids: {len(fa)}; fence B ids: {len(fb)}; all list ids: {len(every)}; since {since:%Y-%m-%d %H:%M}")
    bad = 0
    s = scan_sessions(a.sessions, since, fa, fb, a.history)
    for k, v in s.items():
        print(f"  sessions: {k}: {v}")
    bad += sum(v for k, v in s.items() if k != "Codex records scanned")
    bad += (s["Codex records scanned"] == 0 and not a.allow_no_logs)
    if not a.no_branches:
        br = scan_branches(fa, fb, every)
        print(f"  astra and donnie branches: {len(br)}")
        for name, c in br.items():
            print(f"  branch {name}: " + "; ".join(f"{k} {v}" for k, v in c.items()))
            # Donnie may name design stars (star data is not private, Ahmed 14 Nov 2026); for him only fences, frozen files and
            # commit-message ids count as problems. Codex keeps the stricter rule (any list id).
            skip = {"files changed"} | ({"added lines with any list star id"} if name.startswith("donnie/") else set())
            bad += sum(v for k, v in c.items() if k not in skip)
    if not a.no_data_scan:
        d = scan_data(since)
        print(f"  data files changed outside data\\astra: {sum(d.values())} " + (str(dict(d.most_common(8))) if d else ""))
        print("  (Claude's own runs also change data\\: compare with research/jobs.md before calling it a Codex write)")
    verdict = "CLEAN" if bad == 0 else "NEEDS A LOOK"
    print("VERDICT:", verdict)
    return verdict


if __name__ == "__main__":
    main()
