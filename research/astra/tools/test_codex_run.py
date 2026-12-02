"""Tests for codex_run.py's limit detection and reset parsing (Claude, 15 Nov 2026). Run: python test_codex_run.py"""
import importlib.util, pathlib, tempfile
spec = importlib.util.spec_from_file_location("cr", pathlib.Path(__file__).with_name("codex_run.py")); cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
assert cr.LIMIT_RE.search("You've hit your usage limit. Try again in 2 hours 5 minutes.")
assert cr.LIMIT_RE.search("rate limit reached")
assert not cr.LIMIT_RE.search("DONE: all tests pass")
w = cr.parse_reset("You've hit your usage limit. Try again in 2 hours 5 minutes."); assert w == 2 * 3600 + 5 * 60 + 60, w
w = cr.parse_reset("limit reached, try again in 45 minutes"); assert w == 45 * 60 + 60, w
w = cr.parse_reset("usage limit; resets at 4:05 AM"); assert w is not None and 60 <= w <= 86400 + 60, w
assert cr.parse_reset("usage limit reached") is None
p = pathlib.Path(tempfile.mkdtemp()) / "x.log"
p.write_text("ERROR rmcp::transport::worker: Transport channel closed\nreal line\n\n" + "ERROR rmcp::transport x\n" * 5, encoding="utf-8")
assert cr.real_lines(p) == 1

# --- FIX 108 (30 Nov 2026): the meter stop. Made-up session files and a made-up job only; no Codex is started and no process is killed.
import datetime as dt, json, time, types
T = time.time()
iso = lambda s: dt.datetime.fromtimestamp(s, dt.timezone.utc).isoformat().replace("+00:00", "Z")


def record(at, five, week, five_reset=None, week_reset=None):
    return json.dumps({"timestamp": iso(at), "type": "event_msg", "payload": {"type": "token_count", "rate_limits": {
        "primary": {"used_percent": five, "window_minutes": 300, "resets_at": int(five_reset or T + 9000)},
        "secondary": {"used_percent": week, "window_minutes": 10080, "resets_at": int(week_reset or T + 90000)}, "plan_type": "plus"}}})


d = pathlib.Path(tempfile.mkdtemp())
assert cr.read_meter(d) is None
(d / "rollout-2026-11-30T07-00-00-a.jsonl").write_text(record(T - 900, 54, 23) + "\n" + record(T - 800, 60, 24) + "\n", encoding="utf-8")
(d / "rollout-2026-11-30T08-00-00-b.jsonl").write_text("not json rate_limits\n" + record(T - 100, 98, 30) + "\n" + "{\"rate_limits\": broken\n", encoding="utf-8")
import os
os.utime(d / "rollout-2026-11-30T08-00-00-b.jsonl", (T - 99999, T - 99999))          # an old file time, as on Windows with the file still open
m = cr.read_meter(d)
assert m and m["five"][0] == 98 and m["week"][0] == 30 and abs(m["at"] - (T - 100)) < 1, m
assert cr.used((98.0, T - 1), T) == 0.0 and cr.used((98.0, T + 1), T) == 98.0 and cr.used((98.0, None), T) == 98.0
o = types.SimpleNamespace(max5h=85.0, week_points=5.0, idle=30, hours=2, model="m", effort="e")
mk = lambda five, week, at=T: {"at": at, "five": (float(five), T + 9000), "week": (float(week), T + 90000)}
start = dict(mk(54, 23), read=T)
assert "no Codex meter" in cr.meter_block(o, None, None, T)
assert "98%" in cr.meter_block(o, None, mk(98, 30), T)                                 # the 039 case: it must not start
assert cr.meter_block(o, None, {"at": T, "five": (98.0, T - 5), "week": (30.0, T + 9)}, T) is None    # the 5-hour limit has reset
assert "85%" in cr.meter_block(o, start, mk(85, 24), T) and cr.meter_block(o, start, mk(84.9, 24), T) is None
assert "5 weekly points" in cr.meter_block(o, start, mk(70, 28), T) and cr.meter_block(o, start, mk(70, 27.9), T) is None
assert cr.meter_block(o, dict(mk(10, 98), read=T), mk(10, 2), T) is None               # the week reset: 2 points, not minus 96
assert "no meter reading" in cr.meter_block(o, start, mk(60, 24, T - 50), T + 700, run_start=T)
assert cr.meter_block(o, start, mk(60, 24, T - 50), T + 500, run_start=T) is None      # still inside the first 10 minutes
assert cr.meter_block(o, start, mk(60, 24, T + 10), T + 700, run_start=T) is None


class FakeJob:
    """A made-up Codex process that never ends by itself."""
    pid, polls = 424242, 0

    def __init__(self, *a, **k):
        pass

    def poll(self):
        FakeJob.polls += 1
        assert FakeJob.polls < 50, "the job was never stopped"
        return None


def fake_run(readings):
    """Runs the real run_once loop on the made-up job. Returns (status, killed pids)."""
    killed, seq, keep = [], list(readings), (cr.subprocess.Popen, cr.kill_tree, cr.read_meter, cr.worktree_signature, cr.data_signature, cr.time)
    clock = [T]

    def sleep(sec):
        clock[0] += sec

    cr.subprocess.Popen, cr.kill_tree = FakeJob, killed.append
    cr.read_meter = lambda *a, **k: (seq.pop(0) if len(seq) > 1 else seq[0])
    cr.worktree_signature = cr.data_signature = lambda *a: ""
    cr.time = types.SimpleNamespace(time=lambda: clock[0], sleep=sleep)
    FakeJob.polls = 0
    try:
        status = cr.run_once("codex", o, "prompt", 1, pathlib.Path(tempfile.mkdtemp()), start)[0]
    finally:
        cr.subprocess.Popen, cr.kill_tree, cr.read_meter, cr.worktree_signature, cr.data_signature, cr.time = keep
    return status, killed


assert fake_run([mk(60, 24, T + 1), mk(70, 25, T + 2), mk(86, 26, T + 3)]) == ("METER", [424242])   # over the 5-hour line during the run
assert fake_run([mk(60, 24, T + 1), mk(65, 28, T + 2)]) == ("METER", [424242])                       # over the job's weekly points
assert fake_run([mk(60, 24, T - 50)]) == ("METER", [424242])                                         # no reading of its own in 10 minutes

# Broken versions must be caught: each one brings back a known fault, and the check above must then fail.
def broken(name, value, check):
    keep = getattr(cr, name)
    setattr(cr, name, value)
    try:
        return not check()
    finally:
        setattr(cr, name, keep)


assert broken("used", lambda w, t: w[0], lambda: cr.meter_block(o, None, {"at": T, "five": (98.0, T - 5), "week": (30.0, T + 9)}, T) is None)


def stopped():
    try:
        return fake_run([mk(98, 30, T + 1)])[0] == "METER"
    except AssertionError:
        return False


assert stopped()
assert broken("meter_block", lambda *a, **k: None, stopped)                              # no meter check: the made-up job is never stopped
src = pathlib.Path(__file__).with_name("codex_run.py").read_text(encoding="utf-8")
assert "o.max5h <= 90" in src and src.index("why = meter_block(o, None, start") < src.index('git("checkout", "-B"')   # refused before any branch is made
print("test_codex_run: all checks passed (8 old ones and the FIX 108 meter stop)")

# --- WAKE5H (2 Dec 2026): sleep until the 5-hour reset and continue; never wait out the weekly cap.
import importlib
cr2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr2)
o = types.SimpleNamespace(max5h=85, week_points=20, wait5h=True, wakes=4)
t0 = 1_000_000.0
st = {"week": (8.0, t0 + 900000), "read": t0}
m_full = {"at": t0, "five": (86.0, t0 + 3600), "week": (20.0, t0 + 900000)}
w = cr2.wake_wait(o, st, m_full, t0, "METER", "", 0); assert w == 3600 + 120, w
w = cr2.wake_wait(o, st, {**m_full, "five": (75.0, t0 + 3600)}, t0, "EXITED", "blah PARTIAL, near the five-hour stop", 0); assert w == 3720, w
assert cr2.wake_wait(o, st, {**m_full, "five": (40.0, t0 + 3600)}, t0, "EXITED", "PARTIAL", 0) is None          # 5-hour not near: a real stop
assert cr2.wake_wait(o, st, m_full, t0, "EXITED", "DONE all steps", 0) is None                                 # finished: no wake
assert cr2.wake_wait(o, st, {**m_full, "week": (30.0, t0 + 900000)}, t0, "METER", "", 0) is None                          # weekly cap hit: stop
assert cr2.wake_wait(o, st, m_full, t0, "METER", "", 4) is None                                                # wakes used up
assert cr2.wake_wait(types.SimpleNamespace(**{**vars(o), "wait5h": False}), st, m_full, t0, "METER", "", 0) is None
print("WAKE5H tests ok")
