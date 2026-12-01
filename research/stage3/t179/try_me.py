"""T179 test, no star data. 'info' prints how Python was started. 'pool' gives work to 3 workers. 'hang' starts 3 workers that wait, so the main job can be stopped."""
import json, multiprocessing as mp, os, sys, time


def job(x):
    import numpy as np
    return os.getpid(), float(np.sqrt(np.arange(x * 1000.0)).sum())


def wait(_):
    time.sleep(600)


if __name__ == "__main__":
    if sys.argv[1] == "info":
        import numpy
        print(json.dumps(dict(prefix=sys.prefix, base=sys.base_prefix, exe=sys.executable, argv=sys.argv, path0=sys.path[0], numpy=numpy.__file__, version=sys.version, utf8=sys.flags.utf8_mode,
                              bytecode=sys.dont_write_bytecode, isolated=sys.flags.isolated, hashseed=os.environ.get("PYTHONHASHSEED"))))
    elif sys.argv[1] == "pool":
        with mp.Pool(3) as p:
            r = p.map(job, range(1, 13), chunksize=1)
        print(json.dumps([v for _, v in r]))
    else:
        with mp.Pool(3) as p:
            a = p.map_async(wait, range(3), chunksize=1)
            print("main", os.getpid(), flush=True)
            a.get()
