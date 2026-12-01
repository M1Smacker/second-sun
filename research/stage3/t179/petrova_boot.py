r"""T179: started by Petrova.exe. It makes new workers use Petrova.exe, then runs the script as python.exe would: same arguments, same folder first on the path, and __main__."""
import multiprocessing
import os
import runpy
import sys

if __name__ == "__main__":
    multiprocessing.set_executable(r"D:\second-sun\data\t179\Petrova.exe")
    sys.argv = sys.argv[1:]
    if not sys.flags.safe_path:                     # python.exe puts the script's folder first, unless -I or -P is used
        sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0]))
    runpy.run_path(sys.argv[0], run_name="__main__")
