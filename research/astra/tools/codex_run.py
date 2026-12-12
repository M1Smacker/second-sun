"""Run one Codex job headless and wake Claude when it ends (Claude, 15 Nov 2026; Ahmed asked for this so he is out of the loop overnight).

Starts the Codex app's own CLI (`codex.exe exec`, a NEW chat each run) in the worktree D:\\second-sun-astra on a fresh branch made from main,
with the brief that is already committed on main under research/astra/inbox/. Codex may write only in its worktree and in data\\astra\\<NNN>.
The runner NEVER hangs unseen. It exits (so the background task wakes Claude) on the first of:
  DONE     Codex finished (exit code 0 or not); summary printed: commits, leftovers, last message.
  STALL    no new output and no change in the worktree for --idle minutes: it stops ONLY the process tree it started.
  TIMEOUT  --hours passed: same stop.
  LIMIT    Codex says its usage limit is reached: waits for the reset time if given (else 30 min steps, up to 3 h), restarts the job at most
           --retries times with "continue from the branch" added, then gives up and exits.
  METER    Codex's own meter (its session files) reached --max5h percent of the 5-hour limit (85 by default, never over Ahmed's 90), or this
           job used --week-points weekly points (5 by default), or the job wrote no meter reading for 10 minutes: same stop. It is checked
           before every run, restarts included, and every 30 seconds while a run is alive. It cannot see usage inside one Codex step, so it stops early.
           (FIX 108, 30 Nov 2026: job 039 ended at 98% of 5 hours, and a time limit could not see it.)
  WAKE5H   a run stopped at the 5-hour line or ended PARTIAL near it: sleeps until the 5-hour reset and continues (--wakes, 4 by default;
           --no-wait5h turns it off). The weekly cap is never waited out (Ahmed, 2 Dec 2026).
  REFUSED  a check before the start failed (lock held, dirty worktree, brief missing, codex.exe not found, meter too high or unreadable).
A heartbeat line is printed every 10 minutes. Everything Codex prints goes to data\\astra\\<NNN>\\exec-<n>.log.
Usage:
  python codex_run.py 015 research/astra/inbox/015-drop-tests.md astra/015-drop-tests [--hours 2] [--idle 25] [--model gpt-6.1-sol] [--effort medium]
  python codex_run.py --test          (tiny job on a scratch branch: proves model, sandbox and a commit; deletes the branch after)"""
import argparse, datetime as dt, json, os, pathlib, re, subprocess, sys, time

# CODEX_WORKTREE (24 Nov 2026): a second worktree for a Codex job while a bench runs from D:\second-sun-astra and must not
# have its branch switched (a switch rewrote 14 locked 031 scripts with CRLF bytes on 24 Nov 2026, 11:07 pm).
ASTRA = pathlib.Path(os.environ.get("CODEX_WORKTREE", r"D:\second-sun-astra"))
DEFAULT_ASTRA = pathlib.Path(r"D:\second-sun-astra")
MAIN = pathlib.Path(r"D:\second-sun")
DATA = MAIN / "data" / "astra"
LOCK = ASTRA / ".codex_run.lock"
LIMIT_RE = re.compile(r"usage limit|rate limit|limit reached|hit your .*limit|quota (exceeded|reached)", re.I)   # 5 Dec 2026: bare "quota" removed (a report saying "quotas" looked like a limit)
NOISE = ("rmcp::transport", "Transport channel closed", "error decoding response body")


SESSIONS = pathlib.Path.home() / ".codex" / "sessions"
METER_WAIT = 600          # seconds a new run may go without its own first meter reading


def read_meter(sdir=None, files=4, span=600_000):
    """The newest Codex usage reading: {at, five: (percent, reset), week: (percent, reset)}, or None. File times are not used,
    because Windows does not update them while Codex keeps its session file open: names and record times are."""
    best = None
    for p in sorted(pathlib.Path(sdir or SESSIONS).rglob("rollout-*.jsonl"), key=lambda q: q.name)[-files:]:
        try:
            with open(p, "rb") as fh:
                fh.seek(0, 2)
                fh.seek(max(0, fh.tell() - span))
                lines = fh.read().decode("utf-8", "replace").splitlines()
        except OSError:
            continue
        for line in lines:
            if '"rate_limits"' not in line:
                continue
            try:
                d = json.loads(line)
                at = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
                w = {v["window_minutes"]: (float(v["used_percent"]), v.get("resets_at")) for v in d["payload"]["rate_limits"].values()
                     if isinstance(v, dict) and v.get("window_minutes") in (300, 10080, 43200) and v.get("used_percent") is not None}
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if 300 in w and 10080 in w and (best is None or at > best["at"]):
                best = {"at": at, "five": w[300], "week": w[10080]}
            elif 43200 in w and 300 not in w and (best is None or at > best["at"]):
                # 13 Dec 2026: Ahmed's account is now on the free plan, with ONE 30-day window and no 5-hour or weekly window.
                # Guard on that window in both slots: --max5h is then the monthly stop line and --week-points the job's monthly points.
                best = {"at": at, "five": w[43200], "week": w[43200], "month": True}
    return best


def used(window, t):
    """Percent used at time t: 0 once that window's reset time has passed."""
    pct, reset = window
    return 0.0 if reset and t >= reset else pct


def meter_block(o, start, m, t, run_start=None):
    """Why the job must not start or must stop, or None. start = the reading before run 1."""
    if m is None:
        return "no Codex meter reading could be found"
    if run_start is not None and m["at"] < run_start and t - run_start > METER_WAIT:
        return f"this run wrote no meter reading in {METER_WAIT // 60} minutes"
    five = used(m["five"], t)
    if five >= o.max5h:
        return f"the 5-hour limit is at {five:.0f}%, and the stop line is {o.max5h:.0f}%"
    if start is not None:
        w0, w1 = used(start["week"], start["read"]), used(m["week"], t)
        grew = w1 - w0 if w1 >= w0 else w1               # lower than at the start: the week reset during the job
        if grew >= o.week_points:
            return f"this job has used {grew:.0f} weekly points, and its cap is {o.week_points:.0f}"
    return None


def wake_wait(o, start, m, t, status, text, wakes):
    """WAKE5H: seconds to sleep before continuing the job, or None. Only for the 5-hour window, never the weekly cap."""
    if not getattr(o, "wait5h", True) or wakes >= getattr(o, "wakes", 4) or m is None or not m["five"][1]:
        return None
    if start is not None:                                   # weekly cap checked on its own: meter_block names only the first reason
        w0, w1 = used(start["week"], start["read"]), used(m["week"], t)
        if (w1 - w0 if w1 >= w0 else w1) >= o.week_points:
            return None
    if used(m["five"], t) < o.max5h - 15:
        return None
    if not (status == "METER" or (status == "EXITED" and "PARTIAL" in text[-1500:])):
        return None
    return max(60, m["five"][1] - t + 120)


def now():
    return dt.datetime.now().strftime("%I:%M %p").lstrip("0").lower()


def say(*a):
    print(now(), *a, flush=True)


def git(*a, cwd=ASTRA):
    r = subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def codex_exe():
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-AppxPackage OpenAI.Codex).InstallLocation"],
                       capture_output=True, text=True)
    loc = r.stdout.strip()
    exe = pathlib.Path(loc) / "app" / "resources" / "codex.exe" if loc else None
    return exe if exe and exe.exists() else None


def pid_alive(pid):
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
    return str(pid) in r.stdout


def kill_tree(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)


def worktree_signature():
    _, head, _ = git("rev-parse", "HEAD")
    _, st, _ = git("status", "--porcelain")
    return head + "|" + st


def data_signature(outdir, depth=2):
    """Latest file change time and file count in the job's own data folder, two levels deep (17 Nov 2026: Codex 027 was stopped as STALL
    after 60 min while its replay workers were still writing logs and progress files there, because only Codex's own log and the worktree counted)."""
    newest, count = 0.0, 0
    base = len(pathlib.Path(outdir).parts)
    for root, dirs, files in os.walk(outdir):
        if len(pathlib.Path(root).parts) - base >= depth:
            dirs[:] = []
        for f in files:
            if f.startswith("exec-") or f.startswith("last-message-"):
                continue
            try:
                newest = max(newest, os.stat(os.path.join(root, f)).st_mtime)
                count += 1
            except OSError:
                pass
    return f"{newest:.0f}|{count}"


def parse_reset(text):
    """Return seconds to wait if Codex named a reset time or a delay, else None."""
    m = re.search(r"try again (?:in|after)\s+(?:(\d+)\s*h\w*)?\s*(?:(\d+)\s*m\w*)?", text, re.I)
    if m and (m.group(1) or m.group(2)):
        return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + 60
    m = re.search(r"(?:try again at|resets? at)\s+(\d{1,2}):(\d{2})\s*([AaPp][Mm])?", text)
    if m:
        h, mi = int(m.group(1)), int(m.group(2))
        if m.group(3):
            h = h % 12 + (12 if m.group(3).lower() == "pm" else 0)
        t = dt.datetime.now().replace(hour=h, minute=mi, second=0, microsecond=0)
        if t <= dt.datetime.now():
            t += dt.timedelta(days=1)
        return int((t - dt.datetime.now()).total_seconds()) + 60
    return None


def real_lines(path):
    """Count output lines that are not the known harmless MCP noise (the noise repeats forever and must not count as progress)."""
    if not path.exists():
        return 0
    return sum(1 for l in path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip() and not any(x in l for x in NOISE))


def tail(path, n=25):
    if not path.exists():
        return ""
    lines = [l for l in path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip() and not any(x in l for x in NOISE)]
    return "\n  ".join(lines[-n:])


def run_once(exe, o, prompt, n, outdir, start=None):
    log = outdir / f"exec-{n}.log"
    last = outdir / f"last-message-{n}.txt"
    cmd = [str(exe), "exec", "-m", o.model, "-c", f'model_reasoning_effort="{o.effort}"', "-s", "workspace-write",
           "-c", "sandbox_workspace_write.network_access=true", "-C", str(ASTRA), "--add-dir", str(outdir), "-o", str(last), prompt]
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=str(ASTRA))
    say(f"started Codex run {n} (pid {p.pid}, model {o.model} {o.effort}); log {log}")
    t0 = last_change = last_beat = time.time()
    last_meter = 0.0
    sig, size = worktree_signature() + "|" + data_signature(outdir), 0
    while True:
        rc = p.poll()
        if rc is not None:
            return "EXITED", rc, log, last
        s2, z2 = worktree_signature() + "|" + data_signature(outdir), real_lines(log)
        if s2 != sig or z2 != size:
            sig, size, last_change = s2, z2, time.time()
        if time.time() - last_change > o.idle * 60:
            kill_tree(p.pid)
            return "STALL", None, log, last
        if time.time() - t0 > o.hours * 3600:
            kill_tree(p.pid)
            return "TIMEOUT", None, log, last
        if time.time() - last_meter > 30:
            last_meter = time.time()
            why = meter_block(o, start, read_meter(), time.time(), t0)
            if why:
                kill_tree(p.pid)
                say("METER:", why, "(stopped)")
                return "METER", None, log, last
        if time.time() - last_beat > 600:
            last_beat = time.time()
            say(f"heartbeat: run {n} alive {int((time.time() - t0) / 60)} min, {size} real log lines, last change {int((time.time() - last_change) / 60)} min ago")
        time.sleep(15)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("num", nargs="?"); a.add_argument("brief", nargs="?"); a.add_argument("branch", nargs="?")
    a.add_argument("--hours", type=float, default=2); a.add_argument("--idle", type=float, default=25)
    a.add_argument("--model", default="gpt-6.1-sol"); a.add_argument("--effort", default="medium")  # model: Ahmed 4 Dec 2026, 2:07 am: lighter model by default ("not Astra high everytime"); pass --model gpt-6-astra only when he asks for it
    a.add_argument("--max5h", type=float, default=85); a.add_argument("--week-points", type=float, default=5)
    a.add_argument("--retries", type=int, default=2); a.add_argument("--wakes", type=int, default=4); a.add_argument("--no-wait5h", dest="wait5h", action="store_false"); a.add_argument("--test", action="store_true"); a.add_argument("--stalltest", action="store_true")
    o = a.parse_args()
    if o.stalltest:
        o.test = True
    if o.test:
        o.num, o.brief, o.branch, o.hours, o.idle = "test", None, "astra/test-runner", 0.25, (1.5 if o.stalltest else 8)
    elif not (o.num and o.brief and o.branch):
        sys.exit("usage: codex_run.py NNN research/astra/inbox/NNN-x.md astra/NNN-x  (or --test)")

    if not 0 < o.max5h <= 90 or not o.week_points > 0:
        print("REFUSED: --max5h must be over 0 and at most 90 (Ahmed's limit), and --week-points must be over 0"); return
    start = read_meter()
    why = meter_block(o, None, start, time.time())
    if why and o.wait5h and "5-hour" in why and start["five"][1]:   # WAKE5H before run 1: wait for the 5-hour reset instead of refusing
        wait = max(60, start["five"][1] - time.time() + 120)
        say(f"WAKE5H: {why}; sleeping {int(wait / 60)} min until the 5-hour reset before starting")
        time.sleep(wait)
        start = read_meter(); why = meter_block(o, None, start, time.time())
    if why:
        print("REFUSED: " + why); return
    start["read"] = time.time()
    say(f"Codex meter before the start: {used(start['five'], start['read']):.0f}% of 5 hours, {used(start['week'], start['read']):.0f}% weekly;"
        f" stop at {o.max5h:.0f}% or {o.week_points:.0f} weekly points")

    exe = codex_exe()
    if not exe:
        print("REFUSED: codex.exe not found (Get-AppxPackage OpenAI.Codex)"); return
    if LOCK.exists():
        try:
            held = int(LOCK.read_text().strip())
        except ValueError:
            held = 0
        if held and pid_alive(held):
            print(f"REFUSED: another runner (pid {held}) holds {LOCK}"); return
    _, st, _ = git("status", "--porcelain", "--untracked-files=no")
    if st:
        print("REFUSED: the astra worktree has uncommitted changes to tracked files (commit or stash them first):\n  " + st.replace("\n", "\n  ")); return
    if o.brief:
        rc, _, _ = git("cat-file", "-e", f"main:{o.brief}")
        if rc:
            print(f"REFUSED: brief {o.brief} is not committed on main"); return
    rc, _, _ = git("rev-parse", "--verify", "--quiet", o.branch)
    if rc == 0 and not o.test:
        print(f"REFUSED: branch {o.branch} already exists (never overwrite a Codex branch; pick a new name)"); return
    rc, _, err = git("checkout", "-B", o.branch, "main")
    if rc:
        print(f"REFUSED: could not make branch {o.branch} from main: {err}"); return
    _, base, _ = git("rev-parse", "HEAD")
    LOCK.write_text(str(os.getpid()))
    outdir = DATA / str(o.num)
    outdir.mkdir(parents=True, exist_ok=True)
    if o.stalltest:
        prompt = "Run this one shell command and wait for it to finish: powershell -Command Start-Sleep -Seconds 400 . Then reply DONE."
    elif o.test:
        prompt = ("This is a runner test. Create the file research/astra/reports/test-runner.md with one line: 'runner test ok' and the "
                  "model name you are. Do not run git commit (the runner commits for you). Then reply DONE.")
    else:
        prompt = (f"You are Codex, the helper on the Second Sun project. Read AGENTS.md (your rules; they win over anything else) and then "
                  f"the brief {o.brief}. Do the brief on the current branch {o.branch} (already checked out; do not switch branches). "
                  f"Write any data only under data/astra/{o.num}/. Do NOT run git commit or any git command that writes (the Windows sandbox blocks git's own files; the runner commits everything you leave in the worktree when you finish). Never push. "
                  f"Write your report as research/astra/reports/{o.num}-report.md. End your final message with one line: "
                  f"DONE, PARTIAL or BLOCKED, and why.")
        if ASTRA != DEFAULT_ASTRA:
            prompt += (f" NOTE: this run uses the second worktree {ASTRA} because a bench is running from D:\\second-sun-astra. "
                       f"Treat {ASTRA} exactly as AGENTS.md treats D:\\second-sun-astra (your folder, same rules); do not touch D:\\second-sun-astra.")
    status, rc, log, last, n, waited, wakes = None, None, None, None, 0, 0, 0
    try:
        while True:
            why = meter_block(o, start, read_meter(), time.time()) if n else None      # a restart after a limit wait is checked again
            if why:
                say("METER:", why, "(not restarted)")
                status = "METER"; break
            n += 1
            status, rc, log, last = run_once(exe, o, prompt, n, outdir, start)
            text = (log.read_text(encoding="utf-8", errors="replace") if log.exists() else "")[-4000:]
            if status == "EXITED" and LIMIT_RE.search(text) and not (last.read_text(encoding="utf-8", errors="replace").strip() if last and last.exists() else "") and n <= o.retries:   # 5 Dec 2026: a run that wrote a final message finished normally, whatever words its report holds
                wait = parse_reset(text)
                if wait is None:
                    if waited >= 3 * 3600:
                        status = "LIMIT"; break
                    wait = 1800
                waited += wait
                status = "LIMIT"
                say(f"LIMIT: Codex usage limit; waiting {int(wait / 60)} min, then continuing the same job (try {n + 1})")
                time.sleep(wait)
                prompt += " NOTE: a previous run of this job stopped at the usage limit; check git log on this branch and continue from where it stopped."
                continue
            # WAKE5H (Ahmed, 2 Dec 2026, 9:50 pm: Codex must wake itself when its 5-hour window resets, not wait for him):
            # a run that stopped at the 5-hour line, or ended PARTIAL with the 5-hour window nearly full, sleeps until that
            # window resets and continues the same job. The weekly cap is never waited out: it still stops the job.
            m, t = read_meter(), time.time()
            wait = wake_wait(o, start, m, t, status, text, wakes)
            if wait is not None:
                wakes += 1
                say(f"WAKE5H: 5-hour window at {used(m['five'], t):.0f}%; sleeping {int(wait / 60)} min until it resets, then continuing (wake {wakes} of {o.wakes})")
                time.sleep(wait)
                prompt += " NOTE: a previous run of this job stopped because the 5-hour usage window was nearly full; it has now reset. Check git log and your report on this branch and continue from where it stopped."
                continue
            if status == "EXITED" and LIMIT_RE.search(text) and not (last.read_text(encoding="utf-8", errors="replace").strip() if last and last.exists() else ""):
                status = "LIMIT"
            elif status == "EXITED":
                status = "DONE"
            break
    finally:
        LOCK.unlink(missing_ok=True)
    _, left0, _ = git("status", "--porcelain")
    if left0:                                          # Codex cannot write git's files from its sandbox: commit for it
        first = "(no final message)"
        if last and last.exists():
            first = next((l.strip() for l in last.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()), first)
        git("add", "-A")
        git("commit", "-q", "-m", f"Codex job {o.num} ({status}): {first[:150]}", "-m", "Committed by codex_run.py for Codex (sandboxed).")
    _, commits, _ = git("log", "--format=%h %s", f"{base}..HEAD")
    _, left, _ = git("status", "--porcelain")
    msg = last.read_text(encoding="utf-8", errors="replace").strip()[-1500:] if last and last.exists() else "(no final message)"
    summary = {"status": status, "exit_code": rc, "runs": n, "branch": o.branch, "base": base, "commits": commits.splitlines(),
               "leftovers": left.splitlines(), "ended": now()}
    (outdir / "run-summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"{status} at {now()}: Codex job {o.num} on {o.branch}, exit code {rc}, runs {n}")
    print("commits:\n  " + (commits.replace("\n", "\n  ") or "(none)"))
    print("leftovers:\n  " + (left.replace("\n", "\n  ") or "(none)"))
    print("final message:\n  " + msg.replace("\n", "\n  "))
    if status != "DONE":
        print("log tail:\n  " + tail(log))
    if o.test:
        git("checkout", "--detach", "main")
        git("branch", "-D", o.branch)


if __name__ == "__main__":
    main()
