"""Matched detection test pairs. Compare validation-budgeted detectors."""

import json
from pathlib import Path
import numpy as np
import torch
from torch import nn
from . import monitoring as m, recipe, wpuq
from .suite import wpuq_source as wp
from .suite.deployment import train_cohort


class Autoencoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = nn.LSTM(1, 8, batch_first=True)
        self.decoder = nn.LSTM(8, 8, batch_first=True)
        self.out = nn.Linear(8, 1)

    def forward(self, x):
        _, (h, _) = self.encoder(x)
        return self.out(self.decoder(h.transpose(0, 1).expand(-1, x.shape[1], -1))[0])


def windows(x):
    return np.lib.stride_tricks.sliding_window_view(np.arcsinh(x), 8, axis=1)


def detector(net, x, med, scale, before):
    z = (x - med) / np.maximum(scale, 0.15)
    c = np.cumsum(np.clip(np.nan_to_num(z), -4, 4) - 0.5, axis=1)
    drift = c - np.minimum.accumulate(np.minimum(c, 0), axis=1)
    w = windows(np.c_[before, x])
    a = torch.tensor(w.reshape(-1, 8, 1), dtype=torch.float32)
    with torch.no_grad():
        err = torch.cat(
            [(net(part)[:, -1, 0] - part[:, -1, 0]).abs() for part in a.split(4096)]
        )
    return dict(
        autoencoder=err.numpy().reshape(x.shape),
        cusum=drift,
        spike=np.abs(m.features(x, med, scale, before)[:, :, 3]),
    )


def fit(values):
    rng = np.random.default_rng(98)
    a = np.concatenate(values)
    a = torch.tensor(
        a[rng.choice(len(a), min(50000, len(a)), replace=False), :, None],
        dtype=torch.float32,
    )
    net = Autoencoder()
    opt = torch.optim.Adam(net.parameters(), lr=0.005)
    for _ in range(6):
        for part in a[torch.randperm(len(a))].split(256):
            opt.zero_grad()
            nn.functional.mse_loss(net(part), part).backward()
            opt.step()
    return net.eval()


def main():
    torch.manual_seed(9)
    torch.set_num_threads(2)
    meters, _ = wpuq.load()
    idx = wp.grid(meters)
    wide = wp.wide_p(meters, idx)
    tr, va, te = [
        wp.split_window("main").steps(k, 15) for k in ("train", "val", "test")
    ]
    homes, _ = train_cohort(wide, tr)
    rng = np.random.default_rng(51)
    arrays = []
    train = []
    for h in homes:
        x = wide[h].iloc[tr.start : te.stop].to_numpy(dtype=float).reshape(-1, 96)
        med, scale = m.history(x)
        before = np.vstack([np.full(7, np.nan), x[:-1, -7:]])
        k = (va.start - tr.start) // 96
        f = m.features(x[:k], med[:k], scale[:k], before[:k])
        n = np.isfinite(f).all(2).sum()
        if n:
            rng.choice(
                n, min(n, 2000), replace=False
            )  # reproduce original pair assignment
        w = windows(x[:k]).reshape(-1, 8)
        train.append(w[np.isfinite(w).all(1)])
        arrays.append([a[k:] for a in (x, med, scale, before)])
    net = fit(train)
    torch.save(net.state_dict(), recipe.data_root() / "hybrid/autoencoder.pt")
    x, med, scale, before = [np.concatenate(a) for a in zip(*arrays)]
    valid = np.isfinite(m.features(x, med, scale, before)).all((1, 2))
    val = np.tile(
        np.arange((te.stop - va.start) // 96) < (te.start - va.start) // 96, len(homes)
    )
    a = np.flatnonzero(valid & val)
    b = np.flatnonzero(valid & ~val)
    rng.shuffle(b)
    kinds = np.resize(m.KINDS, len(b))
    altered, spans = m.inject(x[b], kinds, 52)
    if np.isclose(altered, x[b]).all(1).any():
        raise ValueError("unchanged pair")

    def score(i, y):
        return detector(net, y, med[i], scale[i], before[i])

    cv, clean, ab = score(a, x[a]), score(b, x[b]), score(b, altered)
    for group in (cv, clean, ab):
        group["union"] = np.maximum.reduce(
            [
                group[k] / max(np.quantile(cv[k].max(1), 0.98), 1e-6)
                for k in ("spike", "autoencoder", "cusum")
            ]
        )
    output = {}
    for key in cv:
        limit = float(np.quantile(cv[key].max(1), 0.98, method="higher"))
        flags = clean[key] > limit
        output[key] = dict(
            limit=limit,
            validation_days=len(a),
            validation_rate=float((cv[key] > limit).any(1).mean()),
            original_rate=float(flags.any(1).mean()),
            scores={
                k: m.evaluate(
                    flags,
                    ab[key] > limit,
                    spans,
                    np.ones(len(b), bool) if k == "all" else kinds == k,
                )
                for k in ("all", *m.KINDS)
            },
        )
    Path("results/hybrid/anomaly.json").write_text(
        json.dumps(output, indent=2, allow_nan=False)
    )


if __name__ == "__main__":
    main()
