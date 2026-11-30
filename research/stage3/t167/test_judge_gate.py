"""Tests of the lock in judge_t167.py, on MADE-UP files only (Claude, 30 Nov 2026).

It never touches data/t167 or data/astra/037. It loads the script as a module, points its three folders at a new temporary folder, and refuses to go
on if any of them is outside it. A spy on open() records whether the made-up key was opened. Every refusal must leave that key closed."""
import contextlib, hashlib, importlib.util, io, json, os, pathlib, sys, tempfile
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
AREA = tempfile.TemporaryDirectory(prefix="t167-gate-")          # the PC's own temp folder: the USB data drive is slow beside a bench
BASE = pathlib.Path(AREA.name)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def build(root):
    """A complete made-up trial that should PASS."""
    t, a, w = root / "t167", root / "037", root / "wt"
    scripts = w / "research/astra/scripts"
    for d in (t / "items/g2", t / "items/g3", a, scripts):
        d.mkdir(parents=True)
    (scripts / "037_made_up.py").write_bytes(b"print('made up')\n")
    key, rows, n = {}, ["id,judged,score,passes"], 0
    for g, m, removed in (("P", 32, 3), ("K", 38, 32), ("O", 40, 34), ("B", 40, 34)):
        for j in range(m):
            i = f"x{n:03d}"
            n += 1
            key[i] = g
            passes = int(j >= removed)
            rows.append(f"{i},1,{1.0 + 0.001 * n if passes else -1.0 - 0.001 * n},{passes}")
            np.savez(t / f"items/g3/{i}.npz", time=np.arange(50) / 144.0)
    np.savez(t / "items/g2/y000.npz", time=np.arange(50) / 144.0)
    (t / "key-g3.json").write_text(json.dumps(key))
    (t / "plan.json").write_text(json.dumps(dict(items=[dict(id=i, c="g3", star=k // 2) for k, i in enumerate(key)])))
    (a / "tests.json").write_text("{}")
    (a / "g2-summary.json").write_text("{}")

    def digest(folder):
        d = hashlib.sha256()
        for q in sorted(folder.glob("*.npz")):
            d.update(q.name.encode())
            d.update(hashlib.sha256(q.read_bytes()).digest())
        return d.hexdigest()

    (a / "frozen.json").write_text(json.dumps(dict(script_sha256={"037_made_up.py": sha(scripts / "037_made_up.py")},
        tests_sha256=sha(a / "tests.json"), g2_summary_sha256=sha(a / "g2-summary.json"), g2_input_digest=digest(t / "items/g2"))))
    os.utime(a / "frozen.json", (1_700_000_000, 1_700_000_000))
    (a / "g3-scores.csv").write_text("\n".join(rows) + "\n")
    (a / "g3-complete.json").write_text(json.dumps(dict(input_digest=digest(t / "items/g3"), output_sha256=sha(a / "g3-scores.csv"),
                                                        frozen_sha256=sha(a / "frozen.json"))))
    gate(t, a)
    return t, a, w


def gate(t, a, **change):
    note = dict(codex_finished=True, fence_check_explained=True, barred_paths_explained=True, frozen_sha256=sha(a / "frozen.json"),
                scores_sha256=sha(a / "g3-scores.csv"), complete_sha256=sha(a / "g3-complete.json"))
    note.update(change)
    (t / "logs-checked.json").write_text(json.dumps(note))


def run(t, a, w):
    """Runs judge() on the made-up folders. Returns (how it ended, was the key opened, text)."""
    spec = importlib.util.spec_from_file_location("judge_made_up", HERE / "judge_t167.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.T, m.A, m.WT = t.as_posix(), a.as_posix(), w.as_posix()
    for x in (m.T, m.A, m.WT):
        assert pathlib.Path(x).resolve().is_relative_to(BASE.resolve()), "a folder is outside the test area: " + x
    opened = []

    def spy(path, *args, **kw):
        if os.path.basename(str(path)) == "key-g3.json":
            opened.append(str(path))
        assert pathlib.Path(path).resolve().is_relative_to(BASE.resolve()), "opened a file outside the test area"
        return open(path, *args, **kw)

    m.open = spy
    out, end = io.StringIO(), "finished"
    with contextlib.redirect_stdout(out):
        try:
            m.judge()
        except SystemExit as e:
            end = str(e)
    return end, len(opened), out.getvalue()


def edit(path, change):
    d = json.loads(path.read_text())
    change(d)
    path.write_text(json.dumps(d))


def add_row(t, a, w):
    with open(a / "g3-scores.csv", "a") as f:
        f.write("\n")


def freeze_digest(name):
    def go(t, a, w):
        edit(a / "frozen.json", lambda d: d.update({name: "0" * 64}))
        os.utime(a / "frozen.json", (1_700_000_000, 1_700_000_000))
        edit(a / "g3-complete.json", lambda d: d.update(frozen_sha256=sha(a / "frozen.json")))
        gate(t, a)
    return go


def finish_digest(name):
    def go(t, a, w):
        edit(a / "g3-complete.json", lambda d: d.update({name: "0" * 64}))
        gate(t, a)
    return go


def new_item(t, a, w):
    np.savez(t / "items/g2/y001.npz", time=np.arange(50) / 144.0)


def empty_scores(t, a, w):
    (a / "g3-scores.csv").write_text("")
    edit(a / "g3-complete.json", lambda d: d.update(output_sha256=sha(a / "g3-scores.csv")))
    gate(t, a)


REFUSE = [
    ("no record of the checks", lambda t, a, w: (t / "logs-checked.json").unlink(), "do the fence check"),
    ("Codex not finished", lambda t, a, w: gate(t, a, codex_finished=False), "all three checks"),
    ("fence check not explained", lambda t, a, w: gate(t, a, fence_check_explained=False), "all three checks"),
    ("barred paths not explained", lambda t, a, w: gate(t, a, barred_paths_explained="yes"), "all three checks"),
    ("the scores changed after the checks", add_row, "scores_sha256"),
    ("the frozen file changed after the checks", lambda t, a, w: edit(a / "frozen.json", lambda d: d.update(extra=1)), "frozen_sha256"),
    ("the finish record changed after the checks", lambda t, a, w: edit(a / "g3-complete.json", lambda d: d.update(extra=1)), "complete_sha256"),
    ("a script changed after the freeze", lambda t, a, w: (w / "research/astra/scripts/037_made_up.py").write_bytes(b"x"), "hash of 037_made_up.py"),
    ("wrong tests digest", freeze_digest("tests_sha256"), "tests_sha256"),
    ("wrong G2 summary digest", freeze_digest("g2_summary_sha256"), "g2_summary_sha256"),
    ("wrong G2 input digest", freeze_digest("g2_input_digest"), "g2_input_digest"),
    ("a G2 item added later", new_item, "g2_input_digest"),
    ("wrong G3 input digest", finish_digest("input_digest"), "G3 input_digest"),
    ("wrong score digest in the finish record", finish_digest("output_sha256"), "output_sha256"),
    ("wrong frozen digest in the finish record", finish_digest("frozen_sha256"), "frozen_sha256"),
    ("an empty score file (the 6:56 am case)", empty_scores, "does not have the columns"),
    ("no plan file", lambda t, a, w: (t / "plan.json").unlink(), "missing plan.json"),
]

ok = True
for name, change, want in REFUSE:
    with tempfile.TemporaryDirectory(dir=BASE) as d:
        t, a, w = build(pathlib.Path(d))
        change(t, a, w)
        end, n, _ = run(t, a, w)
        good = want in end and end.startswith("STOP") and n == 0 and not (t / "verdict.json").exists() and not (t / "key-opened.json").exists()
        ok &= good
        print(("ok  " if good else "BAD ") + name + ": refused, key closed" if good else "BAD " + name + f": ended '{end}', key opened {n} times")

with tempfile.TemporaryDirectory(dir=BASE) as d:
    t, a, w = build(pathlib.Path(d))
    end, n, text = run(t, a, w)
    v = json.loads((t / "verdict.json").read_text()) if (t / "verdict.json").exists() else {}
    good = end == "finished" and n == 1 and v.get("verdict") == "PASS" and (t / "key-opened.json").exists() and "by_spacing" in v
    ok &= good
    print(("ok  " if good else "BAD ") + f"a complete made-up trial: {end}, key opened {n} time, verdict {v.get('verdict')}")
    end, n, _ = run(t, a, w)
    good = end.startswith("STOP") and n == 0
    ok &= good
    print(("ok  " if good else "BAD ") + "a second run: refused, key closed")

with tempfile.TemporaryDirectory(dir=BASE) as d:
    t, a, w = build(pathlib.Path(d))
    (t / "plan.json").write_text("broken")          # a crash AFTER the key is opened
    try:
        end, n, _ = run(t, a, w)
    except json.JSONDecodeError:
        end, n = "crashed after the key", 1
    core = json.loads((t / "verdict.json").read_text())["verdict"] if (t / "verdict.json").exists() else None
    again, m2, _ = run(t, a, w)
    good = end == "crashed after the key" and core == "PASS" and again.startswith("STOP") and m2 == 0
    ok &= good
    print(("ok  " if good else "BAD ") + "a crash after the key: the core verdict was saved, and a second run was refused")

print("GATE TESTS PASSED" if ok else "GATE TESTS FAILED")
sys.exit(0 if ok else 1)
