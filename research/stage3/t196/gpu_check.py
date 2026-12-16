"""Neural network for Petrova (T196), step 1: does PyTorch run on the RX 6800 XT? (Claude, 17 Dec 2026).
Run with D:/second-sun/.venv-rocm/Scripts/python.exe (separate from Petrova's .venv, which is never touched).
Checks, each printed PASS or FAIL:
 1. torch sees a GPU (torch.cuda is the HIP device on ROCm builds) and names it;
 2. matrix multiply 4096 x 4096: GPU result equals CPU result (relative error < 1e-3), and timing of both;
 3. a small 1D convolutional network on SYNTHETIC light curves (noise + box dips): 300 training steps on the GPU,
    loss falls, and the same forward pass on CPU and GPU agrees (max difference < 1e-3).
Synthetic data only: this is a backend test, not science (any science uses real light, see the Compass review of 15 Dec)."""
import time, sys
import torch, torch.nn as nn

res = {}
print("torch", torch.__version__, "| HIP", getattr(torch.version, "hip", None))
ok = torch.cuda.is_available(); res["gpu_visible"] = ok
print("1. GPU visible:", "PASS" if ok else "FAIL", "|", torch.cuda.get_device_name(0) if ok else "none")
if not ok:
    sys.exit("No GPU: stop here (report Unsuccessful).")
dev = torch.device("cuda")
props = torch.cuda.get_device_properties(0); print("   memory GB", round(props.total_memory / 2**30, 1), "| arch", getattr(props, "gcnArchName", "?"))

torch.manual_seed(0)
a = torch.randn(4096, 4096); b = torch.randn(4096, 4096)
t0 = time.perf_counter(); c_cpu = a @ b; tc = time.perf_counter() - t0
ag, bg = a.to(dev), b.to(dev); (ag @ bg); torch.cuda.synchronize()
t0 = time.perf_counter()
for _ in range(10): c_gpu = ag @ bg
torch.cuda.synchronize(); tg = (time.perf_counter() - t0) / 10
rel = ((c_gpu.cpu() - c_cpu).norm() / c_cpu.norm()).item()
res["matmul"] = rel < 1e-3
print(f"2. matmul 4096: {'PASS' if rel < 1e-3 else 'FAIL'} | rel err {rel:.2e} | CPU {tc*1000:.0f} ms, GPU {tg*1000:.1f} ms ({tc/tg:.0f}x)")

def batch(n, L=1024):
    x = 1 + 0.002 * torch.randn(n, 1, L); y = torch.randint(0, 2, (n,)).float()
    for i in range(n):
        if y[i] > 0:
            w = int(torch.randint(10, 60, (1,))); s = int(torch.randint(0, L - w, (1,))); x[i, 0, s:s + w] -= 0.001 + 0.004 * torch.rand(1)
    return (x - 1) / 0.002, y
net = nn.Sequential(nn.Conv1d(1, 16, 9, padding=4), nn.ReLU(), nn.MaxPool1d(4), nn.Conv1d(16, 32, 9, padding=4), nn.ReLU(),
                    nn.AdaptiveMaxPool1d(1), nn.Flatten(), nn.Linear(32, 1)).to(dev)
opt = torch.optim.Adam(net.parameters(), 1e-3); lossf = nn.BCEWithLogitsLoss(); first = None
t0 = time.perf_counter()
for step in range(300):
    x, y = batch(64); x, y = x.to(dev), y.to(dev)
    loss = lossf(net(x).squeeze(1), y); opt.zero_grad(); loss.backward(); opt.step()
    if first is None: first = loss.item()
torch.cuda.synchronize(); tt = time.perf_counter() - t0
x, y = batch(256); net.eval()
with torch.no_grad():
    pg = net(x.to(dev)).cpu(); pc = net.cpu()(x)
diff = (pg - pc).abs().max().item(); acc = ((pc.squeeze(1) > 0).float() == y).float().mean().item()
res["train"] = loss.item() < first and diff < 1e-3
print(f"3. small network: {'PASS' if res['train'] else 'FAIL'} | loss {first:.3f} -> {loss.item():.3f} in {tt:.1f} s | CPU/GPU max diff {diff:.1e} | synthetic accuracy {acc:.2f}")
print("RESULT:", "Fully successful" if all(res.values()) else "Partially successful", res)
