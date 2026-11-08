"""Laporan kalibrasi & pengujian perangkat terhadap kriteria keberhasilan.

Membaca templat CSV di tests/kalibrasi, tests/uji_akurasi, tests/uji_keandalan yang
sudah diisi, lalu menulis tests/hasil/laporan_uji.md beserta grafik Bland–Altman dan
kurva linearitas GSR. Templat yang belum diisi dilaporkan sebagai "belum ada data".

Contoh:
    python src/calibration_report.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from mfscreen.calibration import bland_altman, cv_percent, fit_gsr, mae, mape, resistance_to_us  # noqa: E402
from mfscreen.paths import load_config, resolve  # noqa: E402


def load_filled(path: Path, required: list[str]) -> pd.DataFrame | None:
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df = df.dropna(subset=required)
    return df if len(df) else None


def ok(flag: bool) -> str:
    return "✅ LULUS" if flag else "❌ BELUM"


def ba_plot(ref, dev, unit: str, title: str, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ref, dev = np.asarray(ref, float), np.asarray(dev, float)
    ba = bland_altman(ref, dev)
    mean, diff = (ref + dev) / 2, dev - ref
    fig, ax = plt.subplots(figsize=(5, 3.4), dpi=150)
    ax.scatter(mean, diff, s=14, color="#2b6c8f")
    for y, ls in ((ba["bias"], "-"), (ba["loa_low"], "--"), (ba["loa_high"], "--")):
        ax.axhline(y, color="#555", ls=ls, lw=1)
    ax.set_xlabel(f"Rerata alat & acuan ({unit})")
    ax.set_ylabel(f"Selisih alat − acuan ({unit})")
    ax.set_title(f"{title}\nbias={ba['bias']:.2f}, LoA=[{ba['loa_low']:.2f}, {ba['loa_high']:.2f}]", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def gsr_plot(g_true, mv, fit, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    c = fit["coeffs"]
    xs = np.linspace(min(mv), max(mv), 100)
    fig, ax = plt.subplots(figsize=(5, 3.4), dpi=150)
    ax.scatter(mv, g_true, s=14, color="#2b6c8f", label="Pengukuran")
    ax.plot(xs, c[0] + c[1] * xs + c[2] * xs**2, color="#c0392b", label=f"Fit (R²={fit['r2']:.3f})")
    ax.set_xlabel("Keluaran ADC (mV)")
    ax.set_ylabel("Konduktansi acuan (µS)")
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="src/config.yaml")
    args = ap.parse_args()
    crit = load_config(args.config)["calibration"]
    T = resolve("tests")
    out = T / "hasil"
    out.mkdir(parents=True, exist_ok=True)
    rows = []  # parameter, metrik, nilai, kriteria, status

    # 1) HR vs oksimeter
    hr = load_filled(T / "uji_akurasi/hr_vs_oksimeter.csv", ["hr_referensi_bpm", "hr_alat_bpm"])
    if hr is not None:
        m, p = mae(hr.hr_referensi_bpm, hr.hr_alat_bpm), mape(hr.hr_referensi_bpm, hr.hr_alat_bpm)
        ba = bland_altman(hr.hr_referensi_bpm, hr.hr_alat_bpm)
        rows += [("Detak jantung", "MAE (bpm)", f"{m:.2f}", f"≤ {crit['hr_mae_bpm']}", None),
                 ("Detak jantung", "MAPE (%)", f"{p:.2f}", f"≤ {crit['hr_mape_pct']}",
                  ok(m <= crit["hr_mae_bpm"] or p <= crit["hr_mape_pct"])),
                 ("Detak jantung", "Bland–Altman bias [LoA]",
                  f"{ba['bias']:.2f} [{ba['loa_low']:.2f}, {ba['loa_high']:.2f}]", "–", None)]
        ba_plot(hr.hr_referensi_bpm, hr.hr_alat_bpm, "bpm", "HR alat vs oksimeter", out / "bland_altman_hr.png")
    else:
        rows.append(("Detak jantung", "–", "belum ada data", "", None))

    # 2) Suhu: objek terkendali + kulit telapak
    for fname, label in (("suhu_titik_terkendali.csv", "Suhu (objek terkendali)"),
                         ("suhu_kulit_responden.csv", "Suhu (kulit telapak)")):
        st = load_filled(T / "kalibrasi" / fname, ["suhu_referensi_c", "suhu_alat_c"])
        if st is None:
            rows.append((label, "–", "belum ada data", "", None))
            continue
        ba = bland_altman(st.suhu_referensi_c, st.suhu_alat_c)
        max_abs = float(np.max(np.abs(st.suhu_alat_c - st.suhu_referensi_c)))
        rows += [(label, "Bias (°C)", f"{ba['bias']:.2f}", "–", None),
                 (label, "MAE (°C)", f"{mae(st.suhu_referensi_c, st.suhu_alat_c):.2f}", "–", None),
                 (label, "Selisih maks (°C)", f"{max_abs:.2f}", f"≤ {crit['temp_max_abs_c']}",
                  ok(max_abs <= crit["temp_max_abs_c"]))]
        if "terkendali" in fname:
            gain, offset = np.polyfit(st.suhu_alat_c, st.suhu_referensi_c, 1)
            rows.append((label, "Koreksi untuk config.h", f"TEMP_GAIN={gain:.4f}, TEMP_OFFSET={offset:.3f}", "–", None))
            ba_plot(st.suhu_referensi_c, st.suhu_alat_c, "°C", "Suhu MLX90614 vs termometer", out / "bland_altman_suhu.png")

    # 3) GSR dengan resistor presisi
    gs = load_filled(T / "kalibrasi/gsr_resistor.csv", ["adc_mv"])
    if gs is not None:
        r = gs["r_multimeter_ohm"].fillna(gs["r_nominal_ohm"]) if "r_multimeter_ohm" in gs else gs["r_nominal_ohm"]
        g_true = resistance_to_us(r)
        fits = {deg: fit_gsr(g_true, gs.adc_mv, deg) for deg in (1, 2)}
        best = 1 if fits[1]["r2"] >= crit["gsr_r2"] else 2
        f = fits[best]
        rows += [("Konduktansi kulit (GSR)", "R² linear", f"{fits[1]['r2']:.4f}", f"≥ {crit['gsr_r2']}",
                  ok(fits[1]["r2"] >= crit["gsr_r2"])),
                 ("Konduktansi kulit (GSR)", f"Error rerata/maks (%) — polinom orde {best}",
                  f"{f['error_pct_mean']:.2f} / {f['error_pct_max']:.2f}", f"≤ {crit['gsr_error_pct']}",
                  ok(f["error_pct_max"] <= crit["gsr_error_pct"])),
                 ("Konduktansi kulit (GSR)", "Koefisien untuk config.h",
                  "GSR_C0={:.6g}, GSR_C1={:.6g}, GSR_C2={:.6g}".format(*f["coeffs"]), "–", None)]
        gsr_plot(g_true, gs.adc_mv, f, out / "gsr_linearitas.png")
    else:
        rows.append(("Konduktansi kulit (GSR)", "–", "belum ada data", "", None))

    # 4) Waktu respons
    wr = load_filled(T / "uji_keandalan/waktu_respons.csv", ["t_akhir_akuisisi_ms", "t_hasil_tampil_ms"])
    if wr is not None:
        dt = (wr.t_hasil_tampil_ms - wr.t_akhir_akuisisi_ms) / 1000
        rows.append(("Waktu respons sistem", "Rerata ± SD (s)", f"{dt.mean():.2f} ± {dt.std(ddof=1):.2f}",
                     f"≤ {crit['response_time_s']}", ok(dt.mean() <= crit["response_time_s"])))
    else:
        rows.append(("Waktu respons sistem", "–", "belum ada data", "", None))

    # 5) Repeatability
    rp = load_filled(T / "uji_keandalan/repeatability.csv", ["hr_bpm"])
    if rp is not None:
        for col, name in (("hr_bpm", "HR"), ("scl_us", "SCL"), ("suhu_c", "Suhu"), ("rmssd_ms", "RMSSD")):
            if col in rp and rp[col].notna().any():
                cv = rp.groupby("responden")[col].apply(cv_percent).mean()
                rows.append(("Repeatability", f"CV rerata {name} (%)", f"{cv:.2f}",
                             f"≤ {crit['repeatability_cv_pct']}", ok(cv <= crit["repeatability_cv_pct"])))
    else:
        rows.append(("Repeatability", "–", "belum ada data", "", None))

    md = ["# Laporan Kalibrasi & Pengujian", "",
          "Dibuat otomatis oleh `src/calibration_report.py`. Jangan diedit manual.", "",
          "| Parameter | Metrik | Nilai | Kriteria | Status |", "|---|---|---|---|---|"]
    md += [f"| {a} | {b} | {c} | {d} | {e or ''} |" for a, b, c, d, e in rows]
    (out / "laporan_uji.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\n[OK] {out / 'laporan_uji.md'}")


if __name__ == "__main__":
    main()
