"""Dataset recipe (axes and shared assumptions), dataset ids and the data root."""
from __future__ import annotations

import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from . import bridge, scenario

DEFAULT_RECIPE = Path(__file__).resolve().parents[2] / "configs" / "data" / "networks.toml"


@dataclass(frozen=True)
class DatasetSpec:
    network: str
    ev_share: float
    seed: int

    @property
    def id(self) -> str:
        return f"{self.network}-ev{round(self.ev_share * 100):02d}-s{self.seed}"


@dataclass(frozen=True)
class Recipe:
    specs: list[DatasetSpec]
    default: list[DatasetSpec]
    ev: dict
    measure: dict
    split: dict
    raw: dict = field(repr=False)
    skipped: list[str] = field(default_factory=list)   # refused axis combinations, one note each


def _expand(networks, ev_shares, seeds, skipped: list[str] | None = None) -> list[DatasetSpec]:
    """All axis combinations, except an external EV fleet on a 2024/2034 grid (refused by the scenario policy,
    see scenario.refusal): those are left out and noted in `skipped`."""
    out = []
    for net in networks:
        for share in ev_shares:
            reason = scenario.refusal(net, share)
            if reason:
                if skipped is not None:
                    skipped.append(f"{net} at ev_share {share}: refused, {reason}")
                continue
            for seed in (seeds[:1] if share == 0 else seeds):  # no EV: nothing random, build once
                out.append(DatasetSpec(net, float(share), int(seed)))
    return out


def load_recipe(path: str | Path) -> Recipe:
    raw = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    unknown = [n for n in raw["networks"] if n not in bridge.NETWORKS]
    if unknown:
        raise ValueError(f"unknown networks in recipe: {unknown}")
    default = raw["default"]
    skipped: list[str] = []
    return Recipe(
        specs=_expand(raw["networks"], raw["ev_shares"], raw["seeds"], skipped),
        default=_expand(raw["networks"], default["ev_shares"], default["seeds"]),
        ev=dict(raw["ev"]),
        measure=dict(raw["measure"]),
        split=dict(raw["split"]),
        raw=raw,
        skipped=skipped,
    )


def parse_id(dataset_id: str, recipe: Recipe | None = None) -> DatasetSpec:
    recipe = recipe or load_recipe(DEFAULT_RECIPE)
    for spec in recipe.specs:
        if spec.id == dataset_id:
            return spec
    refuse_id(dataset_id)
    valid = ", ".join(s.id for s in recipe.specs)
    raise ValueError(f"unknown dataset id {dataset_id!r}; valid ids: {valid}")


def refuse_id(dataset_id: str) -> None:
    """Raise ValueError if the id names an external EV fleet on a 2024/2034 grid (scenario.refusal).

    Checked from the id alone, so a folder built before the refusal existed is refused as well; ids of another
    shape pass (they are not dataset recipes, e.g. test fakes).
    """
    spec = _id_parts(dataset_id)
    reason = spec and spec.network in bridge.NETWORKS and scenario.refusal(spec.network, spec.ev_share)
    if reason:
        raise ValueError(f"dataset id {dataset_id!r} is refused: {reason}")


def _id_parts(dataset_id: str) -> DatasetSpec | None:
    """`<network>-ev<NN>-s<seed>` split into its parts, or None if it does not have that shape."""
    m = re.fullmatch(r"(.+)-ev(\d{2,3})-s(\d+)", dataset_id)
    return DatasetSpec(m[1], int(m[2]) / 100, int(m[3])) if m else None


def _gridform_checkout() -> Path | None:
    """The GRIDFORM checkout: <checkout>/src/gridform/data holds its data, so it is three levels up.

    A data folder that does not sit in that layout is protected on its own.
    """
    gf = bridge.gridform_data_dir()
    if gf is None:
        return None
    gf = gf.resolve()
    return gf.parents[2] if [p.lower() for p in gf.parts[-3:]] == ["src", "gridform", "data"] else gf


def data_root(root: str | Path | None = None) -> Path:
    """The data root (`root`, else GRIDSENSE_DATA, else ~/gridsense-data), refused inside OneDrive or GRIDFORM."""
    raw = str(root) if root is not None else os.environ.get("GRIDSENSE_DATA")
    path = (Path(raw) if raw else Path.home() / "gridsense-data").resolve()
    if "onedrive" in str(path).lower():
        raise ValueError(f"data root {path} is inside OneDrive; set GRIDSENSE_DATA to a local folder")
    gf = _gridform_checkout()
    if gf is not None and (path == gf or gf in path.parents):
        raise ValueError(f"data root {path} is inside the GRIDFORM folder {gf}; GRIDFORM is read-only")
    path.mkdir(parents=True, exist_ok=True)
    return path
