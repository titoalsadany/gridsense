"""Exploratory one-seed architecture screen on measured transformers."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torch import nn
from . import hybrid as p, recipe, wpuq


class Temporal(nn.Module):
    def __init__(self):
        super().__init__()
        layers = []
        for i in range(5):
            layers.extend(
                [nn.Conv1d(2 if i == 0 else 16, 16, 3, dilation=2**i), nn.GELU()]
            )
        self.net = nn.Sequential(*layers)
        self.head = nn.Linear(16, 1)

    def forward(self, x):
        return self.head(self.net(x)[:, :, -1]).flatten()


class Patch(nn.Module):
    def __init__(self):
        super().__init__()
        self.proj = nn.Conv1d(2, 16, 8, stride=8)
        self.pos = nn.Parameter(torch.randn(1, 12, 16) * 0.02)
        self.layer = nn.TransformerEncoderLayer(
            16, 2, 32, dropout=0.05, batch_first=True
        )
        self.head = nn.Linear(192, 1)

    def forward(self, x):
        v = self.proj(x).transpose(1, 2) + self.pos
        return self.head(self.layer(v).flatten(1)).flatten()


def screen(s, fit, cal, device, folder, name):
    x, b = p.features(s.values, s.index)
    y = s.shift(-4).values
    good = np.isfinite(np.column_stack([x, b, y])).all(1)
    tr, va, te = p.partition(
        s.index, good, pd.to_datetime(fit, utc=True), pd.to_datetime(cal, utc=True)
    )
    unit = np.abs(x[tr, 0]).mean()
    z = s.values / unit
    a = torch.tensor(
        np.stack([np.nan_to_num(z), np.isfinite(z)], axis=0),
        device=device,
        dtype=torch.float32,
    )
    a = nn.functional.pad(a, (95, 0)).unfold(1, 96, 1).transpose(0, 1)
    target = torch.tensor(y / unit, device=device, dtype=torch.float32)
    ref = pd.read_parquet(folder / (name + ".parquet"))
    assert np.array_equal(ref.origin, s.index[te])
    rows = {}
    frames = pd.DataFrame({"origin": s.index[te]})
    for cls in (Temporal, Patch):
        torch.manual_seed(9)
        net = cls().to(device)
        opt = torch.optim.AdamW(net.parameters(), lr=0.002)
        j = torch.tensor(tr, device=device)
        for _ in range(8):
            for batch in j[torch.randperm(len(tr), device=device)].split(256):
                opt.zero_grad()
                e = target[batch] - net(a[batch])
                torch.maximum(0.98 * e, -0.02 * e).mean().backward()
                opt.step()
        net.eval()
        with torch.no_grad():
            pred = (
                torch.cat([net(piece) for piece in a.split(1024)]).cpu().numpy() * unit
            )
        v = pred[te] + np.quantile(y[va] - pred[va], 0.98, method="higher")
        frames[cls.__name__] = v
        rows[cls.__name__] = dict(
            scaled=float(p.loss(y[te], v).mean() / unit * 100),
            coverage=float((y[te] <= v).mean()),
        )
        torch.save(net.state_dict(), folder / (name + "_" + cls.__name__ + ".pt"))
    frames.to_parquet(folder / (name + "_screen.parquet"))
    return rows


def main():
    torch.set_num_threads(2)
    root = recipe.data_root()
    folder = root / "hybrid"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(device, flush=True)
    s = (
        pd.read_parquet(
            root / "wpuq" / wpuq.METERS,
            columns=["time", "p_kw"],
            filters=[("id", "==", "TRANSFORMER")],
        )
        .set_index("time")
        .p_kw
    )
    result = {
        "WPuQ": screen(
            s.reindex(
                pd.date_range(
                    "2018-05-01", "2021-01-01", freq="15min", inclusive="left", tz="UTC"
                )
            ),
            "2020-01-01",
            "2020-04-01",
            device,
            folder,
            "WPuQ",
        )
    }
    df = pd.read_csv(folder / "stream.csv", index_col="timestamp")
    df.index = pd.to_datetime(df.index, utc=True)
    df = df.reindex(
        pd.date_range(
            "2025-01-01", "2026-01-01", inclusive="left", freq="15min", tz="UTC"
        )
    )
    for c in df:
        print(c, flush=True)
        result[c] = screen(df[c], "2025-07-01", "2025-10-01", device, folder, c)
        Path("results/hybrid/screen.json").write_text(
            json.dumps(result, indent=2, allow_nan=False)
        )


if __name__ == "__main__":
    main()
