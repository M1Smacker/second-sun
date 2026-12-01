r"""T179: a small, real Petrova search, made to be compared byte for byte between python.exe and Petrova.exe. Nothing is scored, and no dip is printed.
It uses the first 12 files of two T180 stars (design stars that are not in T174): the same cuts and search as T173, both ways up, in a pool of 2 workers.
same_run.py <output file>    saves every event exactly, plus a fingerprint of each searched light curve. It prints only the counts and the file's fingerprint."""
import glob, hashlib, json, os, sys

ROOT = "D:/second-sun"
sys.path.insert(0, f"{ROOT}/research/stage3/t173")


def start():
    import compare as C
    C.init("g2")


def one(job):
    import numpy as np
    import compare as C
    star, p = job
    tf = C.masked(star, p, [])
    if tf is None:
        return os.path.basename(p), None
    t, f = tf
    ev = {}
    for sign in (1, -1):
        ev[str(sign)] = [{k: (float(v).hex() if isinstance(v, (float, np.floating)) else str(v)) for k, v in sorted(e.items())} for e in C.G["S2"].Prod(t, f, sign).events(C.FLOOR)]
    return os.path.basename(p), dict(light=hashlib.sha256(np.ascontiguousarray(t).tobytes() + np.ascontiguousarray(f).tobytes()).hexdigest(), events=ev)


if __name__ == "__main__":
    import multiprocessing as mp
    jobs = [(s, p) for s in (151267228, 300446210) for p in sorted(glob.glob(f"{ROOT}/data/g2/{s}/*.fits"))[:12]]
    with mp.Pool(2, initializer=start) as pool:
        r = pool.map(one, jobs, chunksize=1)
    txt = json.dumps(r, sort_keys=True).encode()
    open(sys.argv[1], "wb").write(txt)
    n = [sum(len(v) for v in x["events"].values()) for _, x in r if x]
    print(len(jobs), "files,", len(n), "searched, any events:", sum(n) > 0, "|", hashlib.sha256(txt).hexdigest()[:16])
