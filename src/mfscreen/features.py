"""Ekstraksi fitur per window dari sinyal PPG, GSR, dan suhu.

Catatan desain: window 5 detik hanya memuat ±4–8 denyut, sehingga SDNN/RMSSD per window
sangat tidak stabil. Uji juga window 30 dan 60 detik (ubah `window_s` di src/config.yaml)
dan laporkan perbandingannya.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .logparse import Session
from .signal_proc import (
    clean_ibi,
    detect_beats,
    gsr_features,
    gsr_to_us,
    hrv_time_domain,
    temp_features,
)


def window_features(
    ppg: np.ndarray,
    fs_ppg: float,
    gsr: np.ndarray,
    fs_gsr: float,
    temp: np.ndarray,
    fs_temp: float,
    window_s: float = 5.0,
    step_s: float = 5.0,
    min_beats: int = 3,
    ppg_band=(0.5, 4.0),
    ppg_invert: bool = True,
    gsr_lp_hz: float = 1.0,
    scr_min_amp: float = 0.05,
) -> pd.DataFrame:
    """Hitung fitur untuk setiap window. Sinyal dianggap mulai bersamaan pada t = 0."""
    ppg = np.asarray(ppg, dtype=float)
    gsr = np.asarray(gsr, dtype=float)
    temp = np.asarray(temp, dtype=float)

    # Deteksi denyut sekali pada seluruh rekaman (filter lebih stabil daripada per window)
    beat_t = np.array([])
    if len(ppg) > int(2 * fs_ppg):
        beat_t = detect_beats(ppg, fs_ppg, band=ppg_band, invert=ppg_invert) / fs_ppg

    duration = min(
        len(ppg) / fs_ppg if len(ppg) else np.inf,
        len(gsr) / fs_gsr if len(gsr) else np.inf,
        len(temp) / fs_temp if len(temp) else np.inf,
    )
    if not np.isfinite(duration) or duration < window_s:
        return pd.DataFrame()

    rows = []
    t0 = 0.0
    while t0 + window_s <= duration + 1e-9:
        t1 = t0 + window_s
        bt = beat_t[(beat_t >= t0) & (beat_t < t1)]
        ibi = clean_ibi(np.diff(bt)) if len(bt) >= 2 else np.array([])
        row = {"t_start_s": t0, "t_end_s": t1}
        row.update(hrv_time_domain(ibi, min_beats=min_beats))
        row.update(gsr_features(gsr[int(t0 * fs_gsr): int(t1 * fs_gsr)], fs_gsr, gsr_lp_hz, scr_min_amp))
        row.update(temp_features(temp[int(t0 * fs_temp): int(t1 * fs_temp)], fs_temp))
        rows.append(row)
        t0 += step_s
    return pd.DataFrame(rows)


def session_window_features(session: Session, cfg: dict) -> pd.DataFrame:
    """Fitur per window untuk satu sesi rekaman perangkat."""
    acq, fc = cfg["acquisition"], cfg["features"]
    fs_ppg = session.fs_ppg or 100.0
    ppg = session.ppg.sort_values("n")["ir"].to_numpy(dtype=float) if len(session.ppg) else np.array([])
    gsr_mv = session.gsr.sort_values("t_ms")["mv"].to_numpy(dtype=float) if len(session.gsr) else np.array([])
    temp = session.temp.sort_values("t_ms")["obj_c"].to_numpy(dtype=float) if len(session.temp) else np.array([])
    return window_features(
        ppg, fs_ppg,
        gsr_to_us(gsr_mv, fc.get("gsr_coeffs", [0, 0, 0])), acq["fs_gsr"],
        temp, acq["fs_temp"],
        window_s=fc["window_s"], step_s=fc["step_s"], min_beats=fc["min_beats"],
        ppg_band=tuple(fc["ppg_band_hz"]), ppg_invert=acq["ppg_invert"],
        gsr_lp_hz=fc["gsr_lowpass_hz"], scr_min_amp=fc["scr_min_amplitude_us"],
    )
