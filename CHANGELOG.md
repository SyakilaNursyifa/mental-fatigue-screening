# Catatan Perubahan

Format: [Keep a Changelog](https://keepachangelog.com/id-ID/1.1.0/). Tag per tahap: `v0.1` integrasi, `v0.2` kalibrasi, `v1.0` akhir.

## [Belum dirilis]
- Routing & fabrikasi PCB, cetak casing
- Integrasi 3 sensor + Nextion (target tag `v0.1`)

## [0.0.1] - 2026-11-08
### Ditambahkan
- Struktur repositori: `docs/`, `hardware/`, `firmware/`, `data/`, `notebooks/`, `src/`, `tests/`, `manuscript/`
- Firmware ESP32 akuisisi simultan *non-blocking* (PPG, GSR, suhu, Nextion) dan I2C scanner
- Pipeline Python: parser log, filter & deteksi denyut, fitur HRV/GSR/suhu, normalisasi *baseline* personal, Random Forest vs *fuzzy* dengan LOSO, laporan kalibrasi
- Templat kalibrasi & pengujian sesuai tabel kriteria keberhasilan
- Dokumentasi: spesifikasi sistem, protokol kalibrasi & pengambilan data, SOP repositori, jadwal, logbook, panduan GitHub
- Draf manuskrip (judul, kontribusi, IMRaD, hasil awal MEFAR)
- BOM diperbarui sesuai implementasi (Nextion, MLX90614; MT3608 dihapus)
