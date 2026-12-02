r"""RS-060 (Claude, 2 Dec 2026): download Gaia DR4 slow eclipsing binaries (vari_eclipsing_binary, frequency < 0.2, P over 5 d)
with positions from all_source_astrometry (gaia_source lacks proper motions for about 3 million binaries: ESA known issue, 2 Dec 2026).
Async TAP at the Heidelberg ARI mirror (ESA's archive refused anonymous jobs on release day: queue of 50 full).
Catalogue columns only. Output: D:\second-sun\data\gaia_dr4_2026-12-02\dr4_slow_ebs.csv
.venv\Scripts\python.exe -I research\stage3\rs060\fetch_dr4_slow_ebs.py"""
import sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET

BASE = "https://gaia.ari.uni-heidelberg.de/tap/async"
OUT = r"D:\second-sun\data\gaia_dr4_2026-12-02\dr4_slow_ebs.csv"
E = ["source_id", "frequency", "frequency_error", "reference_time", "model_type", "num_model_parameters", "reduced_chi2",
     "global_ranking", "derived_primary_ecl_phase", "derived_primary_ecl_phase_error", "derived_primary_ecl_depth",
     "derived_primary_ecl_duration", "derived_secondary_ecl_phase", "derived_secondary_ecl_depth",
     "derived_secondary_ecl_duration", "frequency_rv_consistency_flag", "sample_classification", "g_num_obs",
     "g_signal_to_noise", "g_median", "classification_score"]
A = ["ra", "dec", "pmra", "pmdec", "ref_epoch", "ruwe"]
sql = ("SELECT " + ", ".join(["e." + c for c in E] + ["a." + c for c in A]) +
       " FROM gaiadr4.vari_eclipsing_binary AS e LEFT OUTER JOIN gaiadr4.all_source_astrometry AS a"
       " ON e.source_id = a.source_id WHERE e.frequency < 0.2")


def post(url, data=None):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None)
    return urllib.request.urlopen(req, timeout=120)


def get(url, timeout=60):                  # release-day load: retry 502/503 and timeouts instead of failing
    for k in range(40):
        try:
            return urllib.request.urlopen(url, timeout=timeout).read()
        except Exception as e:
            if getattr(e, "code", None) == 404:
                sys.exit("STOP: job gone (404); the overnight wrapper resubmits")   # 2 Dec: a job vanished once
            print(time.strftime("%H:%M:%S"), "retry", k, url[-40:], e, flush=True)
            time.sleep(180)
    sys.exit("gave up on " + url)


if len(sys.argv) > 1:                      # resume an existing job instead of submitting a new one
    job = sys.argv[1]
else:
    for k in range(80):                    # submitting also fails under load: retry every 3 min
        try:
            job = post(BASE, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql, "MAXREC": "250000", "EXECUTIONDURATION": "14400", "PHASE": "RUN"}).geturl()
            break
        except Exception as e:
            print(time.strftime("%H:%M:%S"), "submit retry", k, e, flush=True); time.sleep(180)
    else:
        sys.exit("could not submit")
print("job", job, flush=True)
print("maxRec ok:", b'"maxrec">250000' in get(job).lower(), flush=True)
import re as _re; print("executionDuration:", _re.findall(rb"<executionDuration>([0-9]+)", get(job)), flush=True)   # 2 Dec, 9:01 pm: first job ABORTED at the 1800 s default
t0 = time.time()
while True:
    phase = get(job + "/phase").decode().strip()
    print(time.strftime("%H:%M:%S"), phase, flush=True)
    if phase in ("COMPLETED", "ERROR", "ABORTED"):
        break
    if time.time() - t0 > 16 * 3600:
        sys.exit("gave up after 16 h")
    time.sleep(180)
if phase != "COMPLETED":
    print(urllib.request.urlopen(job + "/error", timeout=60).read().decode()[:2000])
    sys.exit(1)
data = get(job + "/results/result", timeout=1800)
open(OUT, "wb").write(data)
n = data.count(b"\n") - 1
print("rows", n, "bytes", len(data))
if n != 172199:
    sys.exit("STOP: expected 172,199 rows (count at Heidelberg, 7:32 pm); the answer may be cut off")
