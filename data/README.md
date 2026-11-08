# Data

```
data/
├── metadata.csv        ← satu baris per sesi rekaman (diisi otomatis oleh src/serial_logger.py)
├── raw/                ← log mentah dari perangkat (TIDAK BOLEH diubah)
│   └── S01/
│       ├── S01_baseline_20261201-093000.log
│       └── S01_post_20261201-101500.log
├── processed/          ← fitur & label hasil src/extract_features.py (boleh dibuat ulang)
└── external/           ← dataset publik (MEFAR), tidak di-commit
```

## Aturan

1. **Data mentah tidak diubah.** Koreksi dilakukan di tahap pengolahan (kode), bukan dengan mengedit berkas `.log`.
2. **Anonim.** Responden hanya dikenali lewat ID (`S01`, `S02`, …). Nama, NIM, nomor HP, dan lembar persetujuan **tidak pernah** masuk repositori. Tabel kunci ID ↔ identitas disimpan terpisah oleh ketua tim.
3. **Privasi default.** `.gitignore` mengabaikan `data/raw/**/*.log` dan `data/processed/*`. Hapus baris tersebut hanya bila repositori privat **atau** lembar persetujuan responden mengizinkan data dibagikan terbuka.

## `metadata.csv`

| Kolom | Isi | Contoh |
|---|---|---|
| `subject` | ID anonim responden | `S01` |
| `phase` | `baseline` (istirahat, sebelum tugas) atau `post` (setelah tugas kognitif) | `post` |
| `file` | path log relatif terhadap `data/` | `raw/S01/S01_post_20261201-101500.log` |
| `date` | tanggal rekaman | `2026-12-01` |
| `time_of_day` | pagi / siang / sore / malam (otomatis) | `pagi` |
| `task` | tugas kognitif yang diberikan | `nback` |
| `vas` | skor VAS kelelahan 0–100 mm saat fase tersebut | `55` |
| `notes` | catatan (gangguan, gerakan, dll.) | |

**Label** dihitung otomatis: fase `baseline` = 0; fase `post` = 1 bila VAS_post − VAS_baseline ≥ ambang (`src/config.yaml` → `labels.vas_delta_threshold`), selain itu 0.

## Format log mentah

Lihat `firmware/README.md` bagian *Protokol data serial*. Ringkasnya: baris `P` (PPG 100 Hz), `G` (GSR 20 Hz, mV), `T` (suhu 1 Hz, °C), diapit `#SESSION` dan `#END`.

## Fitur (`processed/features_windows.csv`)

| Kolom | Satuan | Sumber |
|---|---|---|
| `hr_mean` | bpm | PPG → interval antardetak |
| `sdnn_ms`, `rmssd_ms` | ms | HRV domain waktu |
| `n_beats` | – | jumlah denyut valid dalam window |
| `scl_mean`, `scl_std` | µS (mV bila belum dikalibrasi) | GSR yang dihaluskan |
| `scl_slope` | µS/s | kemiringan GSR |
| `scr_count`, `scr_amp_mean` | –, µS | respons konduktansi kulit (puncak) |
| `temp_mean`, `temp_slope` | °C, °C/s | MLX90614 |
