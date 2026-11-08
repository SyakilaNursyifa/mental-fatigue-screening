# Notebook

| Notebook | Isi | Status |
|---|---|---|
| `01_mefar_baseline.ipynb` | Eksperimen awal pada dataset MEFAR: RF 53,05%, SVM 50,01%, XGBoost 48,86% (latih subjek 1–18, uji 19–23, window 5 s) | [ISI: salin notebook yang sudah ada ke sini] |
| `02_mefar_perbaikan.ipynb` | Ulang eksperimen MEFAR dengan perbaikan: standardisasi di dalam *pipeline*, fitur EDA (SCL/SCR/*slope*), LOSO, normalisasi baseline, uji window 5/30/60 s | rencana |
| `03_eksplorasi_data_primer.ipynb` | Visualisasi sinyal mentah, kualitas sinyal, distribusi fitur per fase | rencana |

Notebook dipakai untuk **eksplorasi**. Kode yang sudah stabil dipindah ke `src/mfscreen/` agar bisa diuji dan dipakai ulang:

```python
import sys; sys.path.insert(0, "../src")
from mfscreen.features import window_features
from mfscreen.normalization import baseline_normalize
from mfscreen.models import loso_evaluate
```

Sebelum commit, kosongkan *output* sel berukuran besar (*Kernel → Restart & Clear Output*) agar repositori tetap ringan.
