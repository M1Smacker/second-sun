"""Neural network for Petrova (T196), phase 2 first try: event judge v1 (Claude, 18 Dec 2026, 1:48 am). Development only, NOT a gate run.
Small 1D CNN on data/t196/set_v1.npz (3 channels x 192 bins). Two folds by star: train on one, score the other, then swap.
Report per held-out fold: AUC; at the score that keeps 95% of planted dips, the share of real tier-1 and upside-down Petrova events rejected.
Run with D:\second-sun\.venv-rocm\Scripts\python.exe (RX 6800 XT). Seeded."""
import json, numpy as np, pandas as pd, torch, torch.nn as nn
torch.manual_seed(196); np.random.seed(196)
dev = "cuda" if torch.cuda.is_available() else "cpu"
D = np.load("data/t196/set_v1.npz"); X, y, F = D["X"].copy(), D["label"], D["fold"]
M = pd.read_csv("data/t196/set_v1_meta_PRIVATE.csv")
X[:, 2] = np.nan_to_num(X[:, 2], nan=2.0); X = np.nan_to_num(X, nan=0.0)  # NaN eclipse distance when the star has no clock P
X[:, 0] = np.clip(X[:, 0] / 0.02, -5, 5)  # flux in units of 2%, clipped (eclipses of 10-15% would dominate otherwise)
X[:, 2] = X[:, 2] / 2.0


class Net(nn.Module):
    def __init__(s):
        super().__init__()
        c = lambda i, o: nn.Sequential(nn.Conv1d(i, o, 5, padding=2), nn.BatchNorm1d(o), nn.ReLU(), nn.MaxPool1d(2))
        s.f = nn.Sequential(c(3, 16), c(16, 32), c(32, 64), c(64, 64))
        s.h = nn.Sequential(nn.Flatten(), nn.Dropout(0.3), nn.Linear(64 * 12, 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(s, x):
        return s.h(s.f(x)).squeeze(1)


def auc(s, l):
    o = np.argsort(s); r = np.empty(len(s)); r[o] = np.arange(1, len(s) + 1); p = l == 1
    return (r[p].sum() - p.sum() * (p.sum() + 1) / 2) / (p.sum() * (~p).sum())


out = {}
for test in (0, 1):
    tr, te = F != test, F == test
    net = Net().to(dev); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    w = torch.tensor([(y[tr] == 0).sum() / max((y[tr] == 1).sum(), 1)], device=dev, dtype=torch.float32)
    lossf = nn.BCEWithLogitsLoss(pos_weight=w)
    Xt, yt = torch.tensor(X[tr], device=dev), torch.tensor(y[tr], device=dev, dtype=torch.float32)
    for ep in range(25):
        net.train(); perm = torch.randperm(len(Xt), device=dev)
        for i in range(0, len(perm), 256):
            j = perm[i:i + 256]; xb = Xt[j]
            if np.random.rand() < 0.5: xb = torch.flip(xb, [2])  # time-reversal augmentation (a transit is symmetric)
            opt.zero_grad(); l = lossf(net(xb), yt[j]); l.backward(); opt.step()
    net.eval()
    with torch.no_grad():
        s = torch.cat([net(torch.tensor(X[te][i:i + 1024], device=dev)) for i in range(0, te.sum(), 1024)]).cpu().numpy()
    m = M[te].reset_index(drop=True); lab = y[te]
    thr = np.quantile(s[lab == 1], 0.05)
    t1r = m.tier.isin(["1A", "1B", "1L"]) & (m.kind == "real"); t1f = m.tier.isin(["1A", "1B", "1L"]) & (m.kind == "flip")
    stp = m.tier.isin(["step", "ramp"])
    t2r = (m.tier == "2") & (m.kind == "real"); t2f = (m.tier == "2") & (m.kind == "flip")
    rej = lambda q: f"{int((s[q.values] < thr).sum())} of {int(q.sum())}"
    out[test] = dict(auc=round(float(auc(s, lab)), 4), plants_kept="95% by construction",
                     real_t1_rejected=rej(t1r), flip_t1_rejected=rej(t1f), real_t2_rejected=rej(t2r), steps_ramps_rejected=rej(stp), flip_t2_rejected=rej(t2f),
                     plants_kept_by_depth={f"{a}-{b}": f"{int(((s >= thr) & (m.depth >= a) & (m.depth < b) & (lab == 1)).sum())} of {int(((m.depth >= a) & (m.depth < b) & (lab == 1)).sum())}"
                                           for a, b in ((300, 1000), (1000, 3000), (3000, 20001))})
    print(f"held-out fold {test}:", json.dumps(out[test]), flush=True)
json.dump(out, open("data/t196/train_v1_result.json", "w"), indent=1)
