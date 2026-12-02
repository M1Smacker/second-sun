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


r = post(BASE, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql, "PHASE": "RUN"})
job = r.geturl()
print("job", job, flush=True)
t0 = time.time()
while True:
    phase = urllib.request.urlopen(job + "/phase", timeout=60).read().decode().strip()
    print(time.strftime("%H:%M:%S"), phase, flush=True)
    if phase in ("COMPLETED", "ERROR", "ABORTED"):
        break
    if time.time() - t0 > 4 * 3600:
        sys.exit("gave up after 4 h")
    time.sleep(30)
if phase != "COMPLETED":
    print(urllib.request.urlopen(job + "/error", timeout=60).read().decode()[:2000])
    sys.exit(1)
data = urllib.request.urlopen(job + "/results/result", timeout=1800).read()
open(OUT, "wb").write(data)
print("rows", data.count(b"\n") - 1, "bytes", len(data))
