"""Parser log serial dari firmware `mf_screening` (lihat firmware/README.md)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


@dataclass
class Session:
    session_id: str | None = None
    fs_ppg: float | None = None
    status: dict = field(default_factory=dict)
    ppg: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(columns=["t_ms", "n", "ir", "red"]))
    gsr: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(columns=["t_ms", "mv"]))
    temp: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(columns=["t_ms", "obj_c", "amb_c"]))
    end: dict = field(default_factory=dict)

    @property
    def ppg_time_s(self) -> np.ndarray:
        """Waktu sampel PPG dari nomor sampel (lebih akurat daripada t_ms karena FIFO dikirim berkelompok)."""
        if self.fs_ppg:
            return self.ppg["n"].to_numpy(dtype=float) / self.fs_ppg
        return self.ppg["t_ms"].to_numpy(dtype=float) / 1000.0


def parse_lines(lines: Iterable[str]) -> Session:
    s = Session()
    P, G, T = [], [], []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        parts = line.split(",")
        tag = parts[0]
        try:
            if tag == "P" and len(parts) == 5:
                P.append([int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])])
            elif tag == "G" and len(parts) == 3:
                G.append([int(parts[1]), float(parts[2])])
            elif tag == "T" and len(parts) == 4:
                T.append([int(parts[1]), float(parts[2]), float(parts[3])])
            elif tag == "#SESSION" and len(parts) >= 3:
                s.session_id, s.fs_ppg = parts[1], float(parts[2])
            elif tag == "#STATUS":
                s.status = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
            elif tag == "#END" and len(parts) >= 6:
                s.end = dict(zip(["id", "duration_ms", "n_ppg", "n_gsr", "n_temp"], parts[1:6]))
        except ValueError:
            continue  # baris rusak (mis. terpotong) dilewati
    if P:
        s.ppg = pd.DataFrame(P, columns=["t_ms", "n", "ir", "red"])
    if G:
        s.gsr = pd.DataFrame(G, columns=["t_ms", "mv"])
    if T:
        s.temp = pd.DataFrame(T, columns=["t_ms", "obj_c", "amb_c"])
    return s


def read_log(path: str | Path) -> Session:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return parse_lines(f)
