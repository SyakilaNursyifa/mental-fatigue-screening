"""Metrik kalibrasi & uji akurasi sesuai tabel standar pembanding dan kriteria keberhasilan."""

from __future__ import annotations

import numpy as np


def mae(ref, dev) -> float:
    return float(np.mean(np.abs(np.asarray(dev, float) - np.asarray(ref, float))))


def mape(ref, dev) -> float:
    ref, dev = np.asarray(ref, float), np.asarray(dev, float)
    return float(np.mean(np.abs(dev - ref) / np.abs(ref)) * 100)


def bland_altman(ref, dev) -> dict:
    """Bias (alat − acuan) dan batas kesepakatan 95% (bias ± 1,96·SD)."""
    d = np.asarray(dev, float) - np.asarray(ref, float)
    bias, sd = float(d.mean()), float(d.std(ddof=1)) if len(d) > 1 else 0.0
    return {"bias": bias, "sd": sd, "loa_low": bias - 1.96 * sd, "loa_high": bias + 1.96 * sd, "n": int(len(d))}


def fit_gsr(conductance_us, mv, degree: int = 1) -> dict:
    """Pasang polinomial konduktansi(µS) = f(mV); kembalikan koefisien [c0, c1, c2], R², dan error%."""
    g = np.asarray(conductance_us, float)
    v = np.asarray(mv, float)
    p = np.polyfit(v, g, degree)            # pangkat tertinggi dulu
    pred = np.polyval(p, v)
    ss_res = float(np.sum((g - pred) ** 2))
    ss_tot = float(np.sum((g - g.mean()) ** 2))
    coeffs = list(p[::-1]) + [0.0] * (3 - (degree + 1))   # -> [c0, c1, c2]
    err_pct = np.abs(pred - g) / g * 100
    return {
        "coeffs": [float(c) for c in coeffs[:3]],
        "r2": 1 - ss_res / ss_tot if ss_tot > 0 else float("nan"),
        "error_pct_mean": float(err_pct.mean()),
        "error_pct_max": float(err_pct.max()),
    }


def cv_percent(values) -> float:
    v = np.asarray(values, float)
    m = v.mean()
    return float(v.std(ddof=1) / abs(m) * 100) if len(v) > 1 and m != 0 else float("nan")


def resistance_to_us(r_ohm) -> np.ndarray:
    """Konduktansi resistor acuan dalam µS (1/R)."""
    return 1e6 / np.asarray(r_ohm, float)
