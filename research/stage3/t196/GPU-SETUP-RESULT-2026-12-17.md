# Neural network for Petrova (T196), step 1: GPU setup (17 Dec 2026, 12:14 to 12:35 am, Claude)

Ahmed (16 Dec 11:54 pm): set up the neural network GPU after the lessons and bugs.

**Result: fully successful.** PyTorch runs on the RX 6800 XT (gfx1030) on Windows, no admin, no driver change, Petrova's .venv untouched.

- Environment: `D:\second-sun\.venv-rocm` (Python 3.12, from C:\Python312), 3.9 GB. torch 2.11.0+rocm7.13.0 from AMD's own index https://repo.amd.com/rocm/whl/gfx103X-all/ (rocm-sdk-core 7.13.0 bundles the runtime; HIP_PATH not touched). Download cache and temp on D: (data/rocm_pip). First attempt failed: the 723 MB rocm-sdk-core download was cut at 431 MB (flaky network); retry with longer timeout succeeded. numpy added from the same index.
- `research/stage3/t196/gpu_check.py` (synthetic light only, backend test, not science):
  1. GPU visible: PASS, AMD Radeon RX 6800 XT, 16.0 GB, gfx1030, HIP 7.13.
  2. 4096x4096 matrix multiply: PASS, relative error 1.2e-6; CPU 6,930 ms, GPU 7.2 ms.
  3. Small 1D network, 300 steps: PASS, loss 0.820 to 0.165 in 16.3 s; CPU/GPU outputs agree to 3.8e-6; synthetic accuracy 0.95.
- Warnings seen (harmless for now, watch later): MIOpen "CK grouped conv library not found for gfx1030" (falls back to other convolution kernels); "xnack Off requested" (gfx1030 has no xnack).
- Run it with: `D:\second-sun\.venv-rocm\Scripts\python.exe research\stage3\t196\gpu_check.py`.

Next on the T196 ladder: the dataset (real light, raw-flux plants, never-trained test set), which waits on Ahmed's two answers (false-alarm scoreboard, retrain cadence).
