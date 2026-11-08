"""Ekstraksi fitur per window untuk semua sesi di data/metadata.csv.

Label:
    fase baseline                    -> 0
    fase post, (VAS_post − VAS_baseline) >= ambang -> 1, selain itu 0

Keluaran: data/processed/features_windows.csv

Contoh:
    python src/extract_features.py
    python src/extract_features.py --window 30 --step 15 --out data/processed/features_w30.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from mfscreen.features import session_window_features  # noqa: E402
from mfscreen.logparse import read_log  # noqa: E402
from mfscreen.paths import load_config, resolve  # noqa: E402


def assign_labels(meta: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    lab = cfg["labels"]
    meta = meta.copy()
    base_vas = meta[meta["phase"] == lab["baseline_phase"]].groupby("subject")["vas"].first()
    meta["vas_baseline"] = meta["subject"].map(base_vas)
    meta["delta_vas"] = meta["vas"] - meta["vas_baseline"]
    meta["label"] = 0
    is_post = meta["phase"] == lab["post_phase"]
    meta.loc[is_post & (meta["delta_vas"] >= lab["vas_delta_threshold"]), "label"] = 1
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="src/config.yaml")
    ap.add_argument("--metadata", default="data/metadata.csv")
    ap.add_argument("--window", type=float, default=None, help="timpa window_s")
    ap.add_argument("--step", type=float, default=None, help="timpa step_s")
    ap.add_argument("--out", default="data/processed/features_windows.csv")
    args = ap.parse_args()

    cfg = load_config(args.config)
    if args.window:
        cfg["features"]["window_s"] = args.window
        cfg["features"]["step_s"] = args.step or args.window
    meta_path = resolve(args.metadata)
    if not meta_path.exists():
        sys.exit(f"[GALAT] {meta_path} tidak ada. Rekam data dengan src/serial_logger.py dulu.")
    meta = assign_labels(pd.read_csv(meta_path), cfg)

    frames = []
    for _, row in meta.iterrows():
        log = resolve("data") / row["file"]
        if not log.exists():
            print(f"[LEWATI] berkas tidak ada: {log}")
            continue
        feats = session_window_features(read_log(log), cfg)
        if feats.empty:
            print(f"[LEWATI] rekaman terlalu pendek: {log.name}")
            continue
        for col in ["subject", "phase", "time_of_day", "task", "vas", "delta_vas", "label"]:
            feats.insert(0 if col == "subject" else len(feats.columns), col, row.get(col))
        feats["file"] = row["file"]
        frames.append(feats)
        print(f"[OK] {row['subject']:>5} {row['phase']:<9} {len(feats):4d} window  label={row['label']}")

    if not frames:
        sys.exit("[GALAT] Tidak ada fitur yang dihasilkan.")
    df = pd.concat(frames, ignore_index=True)
    out = resolve(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"\n[OK] {len(df)} window dari {df['subject'].nunique()} subjek -> {out}")
    print(df.groupby(["phase", "label"]).size().rename("n_window").to_string())


if __name__ == "__main__":
    main()
