"""Model klasifikasi dan validasi Leave-One-Subject-Out (LOSO).

- Random Forest dalam Pipeline (imputasi median -> standardisasi -> RF). Standardisasi
  berada DI DALAM pipeline sehingga hanya di-fit pada data latih setiap fold
  (perbaikan masalah #1 pada BM400: SVM gagal karena fitur belum distandardisasi).
- FuzzyFatigueClassifier: pembanding berbasis aturan fuzzy sederhana yang dapat dijelaskan.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def make_random_forest(random_state: int = 42, n_estimators: int = 300) -> Pipeline:
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("rf", RandomForestClassifier(
            n_estimators=n_estimators, class_weight="balanced", random_state=random_state, n_jobs=-1)),
    ])


class FuzzyFatigueClassifier(BaseEstimator, ClassifierMixin):
    """Pembanding fuzzy berbasis aturan (sederhana & dapat dijelaskan).

    Untuk setiap fitur (sebaiknya sudah dinormalisasi terhadap baseline), derajat keanggotaan
    "mengarah ke lelah" dihitung dengan fungsi ramp:
        mu = clip((s * z - a) / (b - a), 0, 1)
    dengan s = arah fitur (+1 naik saat lelah, −1 turun saat lelah).
    Derajat lelah = rerata mu seluruh fitur; kelas 1 bila derajat >= ambang.

    directions="auto": arah tiap fitur ditentukan dari tanda korelasinya dengan label pada data
    latih; ambang dipilih untuk memaksimalkan F1 pada data latih. Ganti dengan aturan pakar
    (dict {indeks_fitur: +1/−1}) bila arah fisiologis sudah ditetapkan dari literatur.
    """

    def __init__(self, a: float = 0.0, b: float = 1.0, directions="auto", threshold=None):
        self.a = a
        self.b = b
        self.directions = directions
        self.threshold = threshold

    def _impute(self, X):
        X = np.asarray(X, dtype=float)
        return np.where(np.isnan(X), self.medians_, X)

    def _degree(self, X):
        Z = self._impute(X) * self.dir_
        mu = np.clip((Z - self.a) / (self.b - self.a), 0.0, 1.0)
        return mu.mean(axis=1)

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=int)
        self.classes_ = np.unique(y)
        self.medians_ = np.nan_to_num(np.nanmedian(X, axis=0))
        Xi = np.where(np.isnan(X), self.medians_, X)
        if isinstance(self.directions, dict):
            d = np.ones(X.shape[1])
            for k, v in self.directions.items():
                d[int(k)] = np.sign(v)
        else:
            d = np.array([
                np.sign(np.corrcoef(Xi[:, j], y)[0, 1]) if np.std(Xi[:, j]) > 0 else 0.0
                for j in range(X.shape[1])
            ])
            d = np.nan_to_num(d)
        self.dir_ = d
        if self.threshold is None:
            deg = self._degree(X)
            grid = np.linspace(0.05, 0.95, 19)
            scores = [f1_score(y, (deg >= t).astype(int), zero_division=0) for t in grid]
            self.threshold_ = float(grid[int(np.argmax(scores))])
        else:
            self.threshold_ = float(self.threshold)
        return self

    def predict_proba(self, X):
        p = self._degree(X)
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return (self._degree(X) >= self.threshold_).astype(int)


def loso_evaluate(
    df: pd.DataFrame,
    feature_cols: list[str],
    label_col: str = "label",
    group_col: str = "subject",
    models: dict | None = None,
) -> dict:
    """Validasi LOSO: setiap subjek diuji sekali dengan model yang dilatih pada subjek lain.

    Mengembalikan metrik gabungan (pooled) + akurasi per subjek untuk setiap model.
    """
    models = models or {"random_forest": make_random_forest(), "fuzzy": FuzzyFatigueClassifier()}
    X = df[feature_cols].to_numpy(dtype=float)
    y = df[label_col].to_numpy(dtype=int)
    groups = df[group_col].to_numpy()
    logo = LeaveOneGroupOut()
    results = {}
    for name, model in models.items():
        y_pred = np.full_like(y, -1)
        per_subject = {}
        for tr, te in logo.split(X, y, groups):
            if len(np.unique(y[tr])) < 2:
                continue
            m = clone(model).fit(X[tr], y[tr])
            y_pred[te] = m.predict(X[te])
            per_subject[str(groups[te][0])] = float(accuracy_score(y[te], y_pred[te]))
        ok = y_pred >= 0
        yt, yp = y[ok], y_pred[ok]
        results[name] = {
            "n_samples": int(ok.sum()),
            "n_subjects": int(len(per_subject)),
            "accuracy": float(accuracy_score(yt, yp)),
            "precision_macro": float(precision_score(yt, yp, average="macro", zero_division=0)),
            "recall_macro": float(recall_score(yt, yp, average="macro", zero_division=0)),
            "f1_macro": float(f1_score(yt, yp, average="macro", zero_division=0)),
            "confusion_matrix": confusion_matrix(yt, yp, labels=[0, 1]).tolist(),
            "accuracy_per_subject": per_subject,
        }
    return results


def feature_importance(df: pd.DataFrame, feature_cols: list[str], label_col: str = "label",
                       random_state: int = 42) -> pd.Series:
    """Feature importance Random Forest (dilatih pada seluruh data) untuk seleksi fitur."""
    pipe = make_random_forest(random_state).fit(df[feature_cols].to_numpy(float), df[label_col].to_numpy(int))
    imp = pipe.named_steps["rf"].feature_importances_
    return pd.Series(imp, index=feature_cols).sort_values(ascending=False)
