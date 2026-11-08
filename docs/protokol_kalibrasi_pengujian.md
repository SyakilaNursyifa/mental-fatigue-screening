# Protokol Kalibrasi & Pengujian

Status mengikuti presentasi UTS PSB II. Kriteria lengkap ada di `tests/README.md`.

| No | Tahap | Isi | Status |
|---|---|---|---|
| 1 | Uji fungsional per sensor | Bentuk gelombang PPG, respons GSR terhadap stimulus, pembacaan MLX90614 stabil | ✅ Sudah |
| 2 | Kalibrasi sensor | GSR dengan resistor presisi; MLX90614 dengan objek suhu terkendali; koefisien koreksi disimpan di firmware | 🟡 Sedang |
| 3 | Uji akurasi vs alat standar | HR, suhu kulit, konduktansi dibandingkan alat pembanding pada titik ukur tetap | 🔴 Rencana |
| 4 | Uji keandalan | *Repeatability* pengguna sama, multi-pengguna, operasi kontinu 1–2 jam | 🔴 Rencana |
| 5 | Uji sistem *end-to-end* | Responden: baseline → tugas kognitif → pengukuran; waktu respons & klasifikasi | 🔴 Rencana |

---

## K-1 · Kalibrasi GSR (resistor presisi)

1. Lepas elektroda; pasang resistor presisi 1% di antara dua terminal elektroda.
2. Ukur nilai resistor sebenarnya dengan multimeter → isi `r_multimeter_ohm`.
3. Jalankan firmware, catat nilai `G,<t>,<mV>` (rerata ±10 detik) → isi `adc_mv`.
4. Ulangi 10 kali untuk setiap resistor (100 k, 220 k, 470 k, 1 M, 2,2 MΩ).
5. `python src/calibration_report.py` → salin `GSR_C0..C2` ke `firmware/mf_screening/config.h`, lalu juga ke `src/config.yaml` (`features.gsr_coeffs`).

## K-2 · Kalibrasi suhu MLX90614

1. Siapkan objek bersuhu terkendali (mis. wadah air dengan termometer digital terkalibrasi) pada 30, 33, 36, dan 39 °C.
2. Posisikan jendela sensor pada jarak yang sama seperti saat telapak tangan diletakkan.
3. Catat 5 pembacaan per titik → `tests/kalibrasi/suhu_titik_terkendali.csv`.
4. Laporan memberi `TEMP_GAIN` & `TEMP_OFFSET` untuk `config.h`.
5. Validasi pada kulit telapak 10 responden → `suhu_kulit_responden.csv`.

## U-1 · Akurasi HR vs oksimeter

1. Oksimeter di jari tangan lain, mulai bersamaan dengan perangkat.
2. Kondisi **istirahat** (duduk 5 menit) lalu **setelah aktivitas ringan** (mis. naik-turun tangga 1 menit).
3. 10 responden × 3 ulangan × 2 kondisi → `tests/uji_akurasi/hr_vs_oksimeter.csv`.

## U-2 · Keandalan

- **Waktu respons:** catat `millis()` saat akuisisi selesai dan saat hasil tampil (atau stopwatch), 10 kali.
- ***Repeatability*:** responden yang sama, kondisi sama, 5 kali berturut-turut (jeda istirahat sama).
- **Operasi kontinu:** jalankan 1–2 jam dari baterai penuh; catat tegangan & status tiap 15 menit.

## U-3 · Uji *end-to-end*

Ikuti `docs/protokol_pengambilan_data.md`, lalu isi `tests/uji_end_to_end/uji_e2e.csv` (apakah tiap tahap berjalan, kategori yang tampil di layar, waktu respons, masalah).
