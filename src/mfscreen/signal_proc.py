"""Pengolahan sinyal: filter Butterworth, deteksi denyut PPG, HRV, fitur GSR dan suhu."""

from __future__ import annotations

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

# ----------------------------------------------------------------------------- filter


def bandpass(x: np.ndarray, fs: float, low: float, high: float, order: int = 3) -> np.ndarray:
    sos = butter(order, [low, high], btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, np.asarray(x, dtype=float))


def lowpass(x: np.ndarray, fs: float, cutoff: float, order: int = 2) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if cutoff >= fs / 2:
        return x
    sos = butter(order, cutoff, btype="lowpass", fs=fs, output="sos")
    padlen = 3 * (2 * len(sos) + 1)
    if len(x) <= padlen:
        return x
    return sosfiltfilt(sos, x)


# ----------------------------------------------------------------------------- PPG / HRV


def detect_beats(ppg: np.ndarray, fs: float, band=(0.5, 4.0), invert: bool = True) -> np.ndarray:
    """Indeks puncak denyut pada sinyal PPG.

    Sinyal di-bandpass (0,5–4 Hz ≈ 30–240 bpm), dibalik bila perlu, lalu puncak dicari
    dengan jarak minimum 0,33 s (≤ 180 bpm) dan prominence relatif terhadap simpangan baku.
    """
    x = bandpass(ppg, fs, band[0], band[1])
    if invert:
        x = -x
    peaks, _ = find_peaks(x, distance=max(1, int(0.33 * fs)), prominence=0.3 * np.std(x))
    return peaks


def clean_ibi(ibi_s: np.ndarray, lo: float = 0.33, hi: float = 1.5, max_rel_dev: float = 0.25) -> np.ndarray:
    """Buang IBI di luar rentang fisiologis (40–180 bpm) dan yang menyimpang jauh dari median."""
    ibi = np.asarray(ibi_s, dtype=float)
    ibi = ibi[(ibi >= lo) & (ibi <= hi)]
    if len(ibi) >= 3:
        med = np.median(ibi)
        ibi = ibi[np.abs(ibi - med) <= max_rel_dev * med]
    return ibi


def hrv_time_domain(ibi_s: np.ndarray, min_beats: int = 3) -> dict:
    """HR rerata (bpm), SDNN & RMSSD (ms) dari deret IBI (detik)."""
    ibi = np.asarray(ibi_s, dtype=float)
    out = {"hr_mean": np.nan, "sdnn_ms": np.nan, "rmssd_ms": np.nan, "n_beats": int(len(ibi))}
    if len(ibi) < 1:
        return out
    out["hr_mean"] = 60.0 / ibi.mean()
    if len(ibi) >= min_beats:
        out["sdnn_ms"] = float(np.std(ibi * 1000, ddof=1))
        out["rmssd_ms"] = float(np.sqrt(np.mean(np.diff(ibi * 1000) ** 2)))
    return out


# ----------------------------------------------------------------------------- GSR


def gsr_to_us(mv: np.ndarray, coeffs) -> np.ndarray:
    """mV -> µS dengan polinomial kalibrasi [c0, c1, c2]. Jika semua 0, kembalikan mV apa adanya."""
    mv = np.asarray(mv, dtype=float)
    c = list(coeffs) + [0.0] * (3 - len(coeffs))
    if not any(c):
        return mv
    return c[0] + c[1] * mv + c[2] * mv**2


def slope_per_s(y: np.ndarray, fs: float) -> float:
    y = np.asarray(y, dtype=float)
    if len(y) < 2 or np.all(np.isnan(y)):
        return np.nan
    t = np.arange(len(y)) / fs
    return float(np.polyfit(t, y, 1)[0])


def gsr_features(gsr: np.ndarray, fs: float, lp_hz: float = 1.0, scr_min_amp: float = 0.05) -> dict:
    """SCL (tingkat konduktansi), kemiringan, serta jumlah & amplitudo respons (SCR)."""
    g = np.asarray(gsr, dtype=float)
    if len(g) < 2:
        return {"scl_mean": np.nan, "scl_std": np.nan, "scl_slope": np.nan, "scr_count": np.nan, "scr_amp_mean": np.nan}
    s = lowpass(g, fs, lp_hz)
    peaks, props = find_peaks(s, prominence=scr_min_amp, distance=max(1, int(1.0 * fs)))
    prom = props.get("prominences", np.array([]))
    return {
        "scl_mean": float(np.mean(s)),
        "scl_std": float(np.std(s)),
        "scl_slope": slope_per_s(s, fs),
        "scr_count": int(len(peaks)),
        "scr_amp_mean": float(np.mean(prom)) if len(prom) else 0.0,
    }


# ----------------------------------------------------------------------------- suhu


def temp_features(temp_c: np.ndarray, fs: float) -> dict:
    t = np.asarray(temp_c, dtype=float)
    if len(t) == 0:
        return {"temp_mean": np.nan, "temp_slope": np.nan}
    return {"temp_mean": float(np.mean(t)), "temp_slope": slope_per_s(t, fs)}
