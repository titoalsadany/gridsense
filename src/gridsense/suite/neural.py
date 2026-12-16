"""Direct monotone quantile forecasts. Origins are the last completed interval."""
import copy
import time
import numpy as np
import torch
from torch import nn

H = np.array([1, 4, 96])
Q = (.50, .95, .98)


def scale(y, end):
    history = np.asarray(y[:end])
    x = history[np.isfinite(history)]
    if not len(x) or np.ptp(x) == 0:
        raise ValueError("Missing or flat training history")
    return max(.01, float(np.mean(np.abs(x))))


def origins(y, start, end, context=672, horizons=H):
    """No label may leave its partition. Earlier context must be observed."""
    t = np.arange(max(context-1, start), end-min(horizons))
    bad = np.r_[0, np.cumsum(~np.isfinite(y))]
    t = t[bad[t+1] == bad[t+1-context]]
    u = t[:, None] + np.asarray(horizons)
    valid = (u < end) & np.isfinite(y[np.minimum(u, end-1)])
    return t[valid.any(1)], valid[valid.any(1)]


class Forecaster(nn.Module):
    def __init__(self, hidden=64):
        super().__init__()
        self.rnn = nn.LSTM(6, hidden, 2, batch_first=True)
        self.head = nn.Linear(hidden, 9)

    def forward(self, x):
        z = self.head(self.rnn(x)[0][:, -1]).reshape(-1, 3, 3)
        return torch.cat([z[..., :1], nn.functional.softplus(z[..., 1:])], -1).cumsum(-1)


class Series:
    def __init__(self, y, calendar, end, device, context=672):
        self.y = np.asarray(y, float)
        self.unit = scale(self.y, end)
        self.x = torch.as_tensor(np.column_stack([self.y/self.unit, calendar]),
                                 dtype=torch.float32, device=device)
        self.lags = torch.arange(1-context, 1, device=device)
        self.context = context

    def rows(self, start, end):
        t, mask = origins(self.y, start, end, self.context)
        u = t[:, None] + H
        labels = self.y[np.where(mask, u, 0)]/self.unit
        return t, torch.as_tensor(np.where(mask, labels, np.nan), device=self.x.device, dtype=torch.float32)

    def inputs(self, t):
        idx = torch.as_tensor(t, device=self.x.device)
        return self.x[idx[:, None] + self.lags]


def pinball(pred, labels):
    q = pred.new_tensor(Q)
    err = torch.nan_to_num(labels)[..., None] - pred
    return torch.maximum(err*q, err*(q-1))[labels.isfinite()].mean()


@torch.no_grad()
def predict(net, series, t, batch=256):
    net.eval()
    return torch.cat([net(series.inputs(t[i:i+batch])) for i in range(0, len(t), batch)]).cpu().numpy()*series.unit


def fit(pool, cfg, seed, device, initial=None, fixed=False):
    """Equal draws per series in expectation. Same draw stream for paired target fits."""
    tic = time.perf_counter()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = Forecaster(cfg["hidden"]).to(device)
    if initial is not None:
        model.load_state_dict(initial)
    opt = torch.optim.Adam(model.parameters(), lr=cfg["lr"])
    train, val = [], []
    for s, end, stop in pool:
        t, y = s.rows(0, end)
        if not len(t):
            raise ValueError("Empty training partition")
        train.append((s, t, y))
        if not fixed:
            tv, yv = s.rows(end, stop)
            if not len(tv):
                continue  # Still train on this series. Other homes can supply selection data.
            k = np.linspace(0, len(tv)-1, min(len(tv), cfg["val_samples"]), dtype=int)
            val.append((s, tv[k], yv[k]))
    if not fixed and not val:
        raise ValueError("Empty selection partition")
    best, weights, log = np.inf, None, []
    for epoch in range(cfg["epochs"]):
        model.train()
        losses = []
        for _ in range(cfg["updates"]):
            s, t, y = train[rng.integers(len(train))]
            ids = rng.integers(len(t), size=cfg["batch"])
            opt.zero_grad(set_to_none=True)
            loss = pinball(model(s.inputs(t[ids])), y[ids])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
            opt.step()
            losses.append(loss.detach())
        model.eval()
        with torch.no_grad():
            score = float(torch.stack([pinball(model(s.inputs(t)), y) for s,t,y in val]).mean()) if val else None
        log.append(dict(train=float(torch.stack(losses).mean()), validation=score))
        if fixed or score < best:
            best, chosen, weights = score, epoch+1, copy.deepcopy(model.state_dict())
        elif epoch+1-chosen >= cfg["patience"]:
            break
    model.load_state_dict(weights)
    return model, dict(curve=log, epoch=chosen, seconds=round(time.perf_counter()-tic, 2))
