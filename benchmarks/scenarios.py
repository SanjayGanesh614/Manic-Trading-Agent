from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import List


def _trending(seed: int, length: int = 120) -> List[float]:
    random.seed(seed)
    p = 100.0
    out = []
    for _ in range(length):
        p += 0.22 + random.uniform(-0.5, 0.6)
        p = max(1.0, p)
        out.append(round(p, 4))
    return out


def _mean_reverting(seed: int, length: int = 120) -> List[float]:
    random.seed(seed)
    p = 100.0
    anchor = 100.0
    out = []
    for _ in range(length):
        force = (anchor - p) * 0.12
        p += force + random.uniform(-1.2, 1.2)
        p = max(1.0, p)
        out.append(round(p, 4))
    return out


def _shock(seed: int, length: int = 120) -> List[float]:
    random.seed(seed)
    p = 100.0
    out = []
    shock_idx = length // 2
    for i in range(length):
        jump = -8.5 if i == shock_idx else 0.0
        p += jump + random.uniform(-2.0, 2.0)
        p = max(1.0, p)
        out.append(round(p, 4))
    return out


def _from_csv(path: str) -> List[float]:
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {path}")
    prices: List[float] = []
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            prices.append(float(row["price"]))
    if not prices:
        raise ValueError("CSV has no prices")
    return prices


def generate_scenario(name: str, seed: int, csv_path: str | None = None) -> List[float]:
    if name == "trending":
        return _trending(seed)
    if name == "mean_reverting":
        return _mean_reverting(seed)
    if name == "shock":
        return _shock(seed)
    if name == "csv":
        if not csv_path:
            raise ValueError("csv_path required for csv scenario")
        return _from_csv(csv_path)
    raise ValueError(f"Unknown scenario: {name}")

