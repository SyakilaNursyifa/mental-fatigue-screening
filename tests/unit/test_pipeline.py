"""Uji otomatis pipeline Python (tanpa perangkat keras). Jalankan:  pytest -q"""

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from extract_features import assign_labels  # noqa: E402
from mfscreen.calibration import bland_altman, cv_percent, fit_gsr, mae, mape, resistance_to_us  # noqa: E402
from mfscreen.features import session_window_features, window_features  # noqa: E402
from mfscreen.logparse import parse_lines  # noqa: E402
from mfscreen.models import FuzzyFatigueClassifier, loso_evaluate, make_random_forest  # noqa: E402
from mfscreen.normalization import baseline_normalize  # noqa: E402
from mfscreen.signal_proc import detect_beats, gsr_features, gsr_to_us, hrv_time_domain  # noqa: E402
from synthetic import make_log_lines  # noqa: E402

CFG = yaml.safe_load((ROOT / "src" / "config.yaml").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- parser
def test_parse_lines_counts_and_rates():
    s = parse_lines(make_log_lines(seconds=10) + ["P,garbage", ""])
    assert s.fs_ppg == 100 and len(s.ppg) == 1000 and len(s.gsr) == 200 and len(s.temp) == 10
    assert s.status["ppg"] == "1" and s.end["n_ppg"] == "1000"
    assert s.ppg_time_s[-1] == pytest.approx(9.99)


# ---------------------------------------------------------------- sinyal
@pytest.mark.parametrize("hr", [60, 75, 95])
def test_heart_rate_detection(hr):
    s = parse_lines(make_log_lines(hr=hr, ibi_sd=0.0, seconds=30, seed=1))
    peaks = detect_beats(s.ppg["ir"].to_numpy(float), 100, invert=True)
    hr_est = 60 / np.median(np.diff(peaks) / 100)
    assert hr_est == pytest.approx(hr, abs=2)


def test_hrv_time_domain_known_values():
    ibi = np.array([0.80, 0.82, 0.78, 0.80])
    out = hrv_time_domain(ibi)
    assert out["hr_mean"] == pytest.approx(75.0)
    assert out["rmssd_ms"] == pytest.approx(np.sqrt(np.mean(np.array([20, -40, 20]) ** 2)))
    assert np.isnan(hrv_time_domain(ibi[:2], min_beats=3)["sdnn_ms"])


def test_gsr_conversion_and_features():
    mv = np.array([100.0, 200.0])
    assert np.allclose(gsr_to_us(mv, [0, 0, 0]), mv)            # belum dikalibrasi -> mV
    assert np.allclose(gsr_to_us(mv, [0.5, 0.01, 0]), [1.5, 2.5])
    t = np.arange(0, 30, 1 / 20)
    g = 5 + 0.02 * t + 0.4 * np.exp(-((t - 15) / 1.5) ** 2)
    f = gsr_features(g, 20)
    assert f["scl_slope"] > 0 and f["scr_count"] >= 1


def test_window_features_shape_and_hr():
    s = parse_lines(make_log_lines(hr=72, seconds=60, seed=2))
    cfg = {**CFG, "features": {**CFG["features"], "window_s": 10, "step_s": 10,
                              "gsr_coeffs": [0, 0.01, 0]}}
    df = session_window_features(s, cfg)
    assert len(df) == 6
    assert df["hr_mean"].median() == pytest.approx(72, abs=4)
    assert df["scl_mean"].median() == pytest.approx(5.0, abs=0.5)
    assert window_features([], 100, [], 20, [], 1).empty


# ---------------------------------------------------------------- normalisasi
def test_baseline_normalize():
    df = pd.DataFrame({"subject": ["A"] * 4 + ["B"] * 4,
                       "phase": ["baseline", "baseline", "post", "post"] * 2,
                       "x": [10, 12, 20, 22, 100, 104, 110, 112]})
    z = baseline_normalize(df, ["x"], method="zscore")
    assert z[z.phase == "baseline"].groupby("subject")["x"].mean().abs().max() < 1e-9
    assert (z[z.phase == "post"]["x"] > 0).all()
    d = baseline_normalize(df, ["x"], method="delta")
    assert d.loc[2, "x"] == 9 and d.loc[6, "x"] == 8
    with pytest.raises(ValueError):
        baseline_normalize(df[df.phase == "post"], ["x"])


# ---------------------------------------------------------------- label
def test_assign_labels():
    meta = pd.DataFrame({"subject": ["S1", "S1", "S2", "S2"], "phase": ["baseline", "post"] * 2,
                         "vas": [20, 50, 30, 35]})
    out = assign_labels(meta, CFG)
    assert out["label"].tolist() == [0, 1, 0, 0]


# ---------------------------------------------------------------- end-to-end LOSO
def build_dataset(n_subjects=6, seconds=60):
    cfg = {**CFG, "features": {**CFG["features"], "window_s": 10, "step_s": 10, "gsr_coeffs": [0, 0.01, 0]}}
    rows = []
    for k in range(n_subjects):
        base_hr, base_scl, base_t = 62 + 4 * k, 3 + k, 32 + 0.3 * k        # variasi antarindividu
        for phase, label, dhr, dscl, dt, sd in (("baseline", 0, 0, 0, 0, 0.05), ("post", 1, 10, 1.5, -0.6, 0.02)):
            s = parse_lines(make_log_lines(hr=base_hr + dhr, ibi_sd=sd, scl_us=base_scl + dscl,
                                           temp_c=base_t + dt, seconds=seconds, seed=10 * k + label))
            f = session_window_features(s, cfg)
            f["subject"], f["phase"], f["label"] = f"S{k}", phase, label
            rows.append(f)
    return pd.concat(rows, ignore_index=True)


def test_loso_end_to_end_with_baseline_normalization():
    df = build_dataset()
    feats = ["hr_mean", "rmssd_ms", "scl_mean", "temp_mean"]
    d = baseline_normalize(df, feats, method="zscore")
    res = loso_evaluate(d, feats, models={"random_forest": make_random_forest(0, n_estimators=100),
                                          "fuzzy": FuzzyFatigueClassifier()})
    assert res["random_forest"]["n_subjects"] == 6
    assert res["random_forest"]["accuracy"] > 0.85
    assert res["fuzzy"]["accuracy"] > 0.75
    assert np.array(res["random_forest"]["confusion_matrix"]).sum() == len(df)


# ---------------------------------------------------------------- kalibrasi
def test_calibration_metrics():
    ref, dev = np.array([60, 80, 100.0]), np.array([62, 78, 103.0])
    assert mae(ref, dev) == pytest.approx(7 / 3)
    assert mape(ref, dev) == pytest.approx(np.mean([2 / 60, 2 / 80, 3 / 100]) * 100)
    ba = bland_altman(ref, dev)
    assert ba["bias"] == pytest.approx(1.0) and ba["loa_low"] < ba["bias"] < ba["loa_high"]
    g = resistance_to_us([100e3, 220e3, 470e3, 1e6, 2.2e6])
    assert g[0] == pytest.approx(10.0)
    fit = fit_gsr(g, 50 + 30 * g, degree=1)
    assert fit["r2"] == pytest.approx(1.0) and fit["coeffs"][1] == pytest.approx(1 / 30)
    assert cv_percent([10, 10, 10]) == 0


# ---------------------------------------------------------------- konsistensi firmware <-> Python
def test_firmware_rates_match_python_config():
    h = (ROOT / "firmware" / "mf_screening" / "config.h").read_text(encoding="utf-8")
    define = {m[0]: m[1] for m in re.findall(r"#define\s+(\w+)\s+([0-9.]+)", h)}
    assert 1000 / float(define["GSR_PERIOD_MS"]) == CFG["acquisition"]["fs_gsr"]
    assert 1000 / float(define["TEMP_PERIOD_MS"]) == CFG["acquisition"]["fs_temp"]
    assert int(define["I2C_CLOCK_HZ"]) <= 100000      # batas MLX90614
