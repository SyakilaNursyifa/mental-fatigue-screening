# Pengujian (`tests/`)

Folder ini berisi dua jenis pengujian:

| Folder | Isi | Siapa yang mengisi |
|---|---|---|
| `kalibrasi/` | Templat data kalibrasi GSR & suhu | diisi manual saat kalibrasi |
| `uji_akurasi/` | Templat HR alat vs oksimeter | diisi manual |
| `uji_keandalan/` | Waktu respons, *repeatability*, operasi kontinu 1–2 jam | diisi manual |
| `uji_end_to_end/` | Rekap uji sistem lengkap per responden | diisi manual |
| `hasil/` | Laporan & grafik otomatis | dibuat oleh `src/calibration_report.py` dan `src/train_evaluate.py` |
| `unit/` | Uji otomatis kode Python (pytest) | dijalankan otomatis oleh GitHub Actions |

## Kriteria keberhasilan

| Parameter | Alat standar pembanding | Titik ukur | Pengulangan | Evaluasi | Kriteria | Templat |
|---|---|---|---|---|---|---|
| Detak jantung (HR) | Oksimeter jari komersial | Istirahat & setelah aktivitas ringan (±60–120 bpm) | 10 responden × 3 × 2 kondisi | MAE, MAPE, Bland–Altman | Error ≤ ±10% atau ±5 bpm | `uji_akurasi/hr_vs_oksimeter.csv` |
| Suhu kulit (MLX90614) | Termometer digital terkalibrasi | Objek terkendali 30, 33, 36, 39 °C + kulit telapak | 5 kali per titik; 10 responden | Bias, MAE | Selisih ≤ ±0,5 °C | `kalibrasi/suhu_titik_terkendali.csv`, `kalibrasi/suhu_kulit_responden.csv` |
| Konduktansi kulit (GSR) | Resistor presisi 1% + multimeter | 5 nilai 100 kΩ–2,2 MΩ (≈0,45–10 µS) | 10 kali per nilai | Error %, linearitas R² | Error ≤ 10%; R² ≥ 0,95 | `kalibrasi/gsr_resistor.csv` |
| Waktu respons sistem | Stopwatch / *timestamp* firmware | Akhir akuisisi → hasil tampil | 10 kali | Rerata ± SD | ≤ 5 detik | `uji_keandalan/waktu_respons.csv` |
| *Repeatability* | Pengukuran ulang alat sendiri | Pengguna sama, kondisi sama | 5 kali per responden | Koefisien variasi (CV) | CV ≤ 5% | `uji_keandalan/repeatability.csv` |

Kriteria dapat diubah di `src/config.yaml` (bagian `calibration`).

## Cara memakai

1. Isi kolom pengukuran pada templat CSV (buka dengan Excel/Google Sheets, simpan tetap sebagai **CSV**).
2. Jalankan `python src/calibration_report.py`.
3. Buka `tests/hasil/laporan_uji.md`. Laporan berisi status ✅/❌ setiap kriteria, koefisien kalibrasi untuk `firmware/mf_screening/config.h`, serta grafik Bland–Altman dan linearitas GSR.
4. Commit templat yang sudah terisi beserta isi `hasil/` dengan pesan seperti `test: kalibrasi GSR 5 titik`.

> Templat GSR menyarankan resistor 100 k, 220 k, 470 k, 1 M, dan 2,2 MΩ. Ganti bila nilai yang tersedia berbeda; ukur nilai sebenarnya dengan multimeter di kolom `r_multimeter_ohm`.
