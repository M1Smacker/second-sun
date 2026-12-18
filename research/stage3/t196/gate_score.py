"""T156 gate, step 2 (Claude, 18 Dec 2026, 11:38 am). Same network, preprocessing and seed as train_v1.py. For each fold: train on the other fold
of set_v1, threshold = score that keeps 95% of the HELD-OUT fold's planted dips, then score the T156 bench windows (data/t196/gate_p14.npz,
plants Petrova 1.4 found). Reports bench plants (all found, and top tier) the network would reject. Run with .venv-rocm."""
import json, numpy as np, pandas as pd, torch, torch.nn as nn
torch.manual_seed(196); np.random.seed(196)
dev = "cuda" if torch.cuda.is_available() else "cpu"
def prep(X):
    X = X.copy(); X[:, 2] = np.nan_to_num(X[:, 2], nan=2.0); X = np.nan_to_num(X, nan=0.0)
    X[:, 0] = np.clip(X[:, 0] / 0.02, -5, 5); X[:, 2] = X[:, 2] / 2.0; return X.astype(np.float32)
D = np.load("data/t196/set_v1.npz"); X, y, F = prep(D["X"]), D["label"], D["fold"]
G = np.load("data/t196/gate_p14.npz"); XG, top = prep(G["X"]), G["top"].astype(bool)
class Net(nn.Module):
    def __init__(s):
        super().__init__()
        c = lambda i, o: nn.Sequential(nn.Conv1d(i, o, 5, padding=2), nn.BatchNorm1d(o), nn.ReLU(), nn.MaxPool1d(2))
        s.f = nn.Sequential(c(3, 16), c(16, 32), c(32, 64), c(64, 64))
        s.h = nn.Sequential(nn.Flatten(), nn.Dropout(0.3), nn.Linear(64 * 12, 64), nn.ReLU(), nn.Linear(64, 1))
    def forward(s, x): return s.h(s.f(x)).squeeze(1)
def score(net, A):
    with torch.no_grad(): return torch.cat([net(torch.tensor(A[i:i + 1024], device=dev)) for i in range(0, len(A), 1024)]).cpu().numpy()
out = {}
for test in (0, 1):
    tr, te = F != test, F == test
    net = Net().to(dev); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    w = torch.tensor([(y[tr] == 0).sum() / max((y[tr] == 1).sum(), 1)], device=dev, dtype=torch.float32); lossf = nn.BCEWithLogitsLoss(pos_weight=w)
    Xt, yt = torch.tensor(X[tr], device=dev), torch.tensor(y[tr], device=dev, dtype=torch.float32)
    for ep in range(25):
        net.train(); perm = torch.randperm(len(Xt), device=dev)
        for i in range(0, len(perm), 256):
            j = perm[i:i + 256]; xb = Xt[j]
            if np.random.rand() < 0.5: xb = torch.flip(xb, [2])
            opt.zero_grad(); l = lossf(net(xb), yt[j]); l.backward(); opt.step()
    net.eval(); s = score(net, X[te]); thr = np.quantile(s[y[te] == 1], 0.05); g = score(net, XG)
    out[test] = dict(bench_found_rejected=f"{int((g < thr).sum())} of {len(g)}", bench_top_tier_rejected=f"{int((g[top] < thr).sum())} of {int(top.sum())}")
    print(f"model trained on fold {1 - test}:", json.dumps(out[test]), flush=True)
json.dump(out, open("data/t196/gate_p14_result.json", "w"), indent=1)
