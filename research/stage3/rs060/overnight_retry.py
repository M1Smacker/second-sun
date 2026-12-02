r"""Run a fetch script until it succeeds (exit 0), resubmitting a NEW job after an abort, error or vanished job (Claude, 2 Dec 2026,
Ahmed wanted the Gaia downloads left overnight safely). At most 8 tries, 10 minutes apart. Usage: python overnight_retry.py <log> <script>"""
import subprocess, sys, time
log, script = sys.argv[1], sys.argv[2]
for k in range(1, 9):
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"\n=== try {k} at {time.strftime('%H:%M:%S')} ===\n"); f.flush()
        rc = subprocess.call([sys.executable, "-I", script], stdout=f, stderr=subprocess.STDOUT)
        f.write(f"=== try {k} exit {rc} at {time.strftime('%H:%M:%S')} ===\n")
    if rc == 0:
        sys.exit(0)
    time.sleep(600)
sys.exit("gave up after 8 tries")
