"""Latih & evaluasi klasifikasi mental fatigue dengan validasi LOSO.

Membandingkan Random Forest vs pembanding fuzzy, masing-masing dengan normalisasi
baseline personal (zscore / delta) dan tanpa normalisasi — untuk menguji kontribusi #2.

Keluaran (tests/hasil/):
    klasifikasi_metrik.json, klasifikasi_ringkas.md, klasifikasi_cm_<model>_<norm>.png,
    feature_importance.csv

Contoh:
    python src/train_evaluate.py
    python src/train_evaluate.py --features data/processed/features_w30.csv --norm zscore
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from mfscreen.models import FuzzyFatigueClassifier, feature_importance, loso_evaluate, make_random_forest  # noqa: E402
from mfscreen.normalization import baseline_normalize  # noqa: E402
from mfscreen.paths import load_config, resolve  # noqa: E402


def plot_cm(cm, title: str, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(3.6, 3.2), dpi=150)
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i][j]:,}".replace(",", "."), ha="center", va="center",
                    color="white" if cm[i][j] > max(map(max, cm)) / 2 else "black")
    ax.set_xticks([0, 1], ["Tidak lelah", "Lelah"])
    ax.set_yticks([0, 1], ["Tidak lelah", "Lelah"])
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Label sebenarnya")
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="src/config.yaml")
    ap.add_argument("--features", default="data/processed/features_windows.csv")
    ap.add_argument("--norm", nargs="+", default=["zscore", "delta", "none"])
    ap.add_argument("--out", default="tests/hasil")
    args = ap.parse_args()

    cfg = load_config(args.config)
    fpath = resolve(args.features)
    if not fpath.exists():
        sys.exit(f"[GALAT] {fpath} tidak ada. Jalankan src/extract_features.py dulu.")
    df = pd.read_csv(fpath)
    feats = [c for c in cfg["model"]["features"] if c in df.columns]
    if df["subject"].nunique() < 3:
        sys.exit("[GALAT] LOSO butuh minimal 3 subjek.")
    rs = cfg["model"]["random_state"]
    out_dir = resolve(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    all_res, rows = {}, []
    for norm in args.norm:
        d = baseline_normalize(df, feats, baseline_phase=cfg["labels"]["baseline_phase"], method=norm)
        res = loso_evaluate(d, feats, models={
            "random_forest": make_random_forest(rs),
            "fuzzy": FuzzyFatigueClassifier(),
        })
        all_res[norm] = res
        for model, m in res.items():
            rows.append({"model": model, "normalisasi": norm, **{k: m[k] for k in
                         ["n_subjects", "n_samples", "accuracy", "precision_macro", "recall_macro", "f1_macro"]}})
            plot_cm(m["confusion_matrix"], f"{model} | norm={norm}", out_dir / f"klasifikasi_cm_{model}_{norm}.png")

    (out_dir / "klasifikasi_metrik.json").write_text(json.dumps(all_res, indent=2), encoding="utf-8")
    tab = pd.DataFrame(rows)
    tgt = cfg["targets"]
    tab["target_tercapai"] = (tab["accuracy"] >= tgt["accuracy"]) & (tab["f1_macro"] >= tgt["f1"])
    md = ["| Model | Normalisasi | Subjek | Window | Akurasi | Presisi | Recall | F1 | Target ≥ 0,70 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for _, r in tab.iterrows():
        md.append(f"| {r.model} | {r.normalisasi} | {r.n_subjects} | {r.n_samples} | {r.accuracy:.3f} | "
                  f"{r.precision_macro:.3f} | {r.recall_macro:.3f} | {r.f1_macro:.3f} | "
                  f"{'✅' if r.target_tercapai else '❌'} |")
    (out_dir / "klasifikasi_ringkas.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))

    best_norm = tab[tab.model == "random_forest"].sort_values("f1_macro").iloc[-1].normalisasi
    d = baseline_normalize(df, feats, baseline_phase=cfg["labels"]["baseline_phase"], method=best_norm)
    imp = feature_importance(d, feats, random_state=rs)
    imp.rename("importance").to_csv(out_dir / "feature_importance.csv")
    print(f"\nFeature importance (RF, norm={best_norm}):\n{imp.round(3).to_string()}")
    print(f"\n[OK] Hasil tersimpan di {out_dir}")


if __name__ == "__main__":
    main()
