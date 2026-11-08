"""Normalisasi fitur terhadap baseline personal (kontribusi penelitian #2).

Untuk setiap subjek, statistik dihitung HANYA dari window fase baseline subjek itu sendiri,
lalu diterapkan ke semua window subjek tersebut. Karena hanya memakai data subjek yang sama,
cara ini tidak membocorkan informasi antar-subjek pada validasi LOSO dan dapat diterapkan
di perangkat (pengguna merekam baseline sebelum pengukuran).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def baseline_normalize(
    df: pd.DataFrame,
    feature_cols: list[str],
    subject_col: str = "subject",
    phase_col: str = "phase",
    baseline_phase: str = "baseline",
    method: str = "zscore",
    eps: float = 1e-6,
) -> pd.DataFrame:
    """Kembalikan salinan df dengan fitur dinormalisasi per subjek.

    method:
        zscore : (x - mean_baseline) / std_baseline   (jatuh ke `delta` bila std tidak tersedia)
        delta  : x - mean_baseline
        none   : tanpa normalisasi
    """
    if method == "none":
        return df.copy()
    if method not in {"zscore", "delta"}:
        raise ValueError("method harus zscore, delta, atau none")
    out = df.copy()
    out[feature_cols] = out[feature_cols].astype(float)
    for subj, idx in out.groupby(subject_col).groups.items():
        sub = out.loc[idx]
        base = sub[sub[phase_col] == baseline_phase][feature_cols]
        if base.empty:
            raise ValueError(f"Subjek {subj} tidak memiliki data fase '{baseline_phase}'")
        mu = base.mean()
        if method == "zscore":
            sd = base.std(ddof=1)
            sd = sd.where(sd.notna() & (sd > eps), np.nan)
            z = (sub[feature_cols] - mu) / sd
            # fitur dengan std baseline tak tersedia -> pakai selisih
            z = z.fillna(sub[feature_cols] - mu)
            out.loc[idx, feature_cols] = z
        else:
            out.loc[idx, feature_cols] = sub[feature_cols] - mu
    return out
