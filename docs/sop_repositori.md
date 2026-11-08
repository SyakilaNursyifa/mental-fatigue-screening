# SOP Repositori & Kolaborasi Tim

## 1. Pembagian peran

| Anggota | Peran | Folder utama |
|---|---|---|
| Rifdah Dwi Nabillah (Ketua) | Koordinasi, integrasi *hardware–software*, akuisisi & pelabelan data, pengolahan data/ML, penulisan manuskrip | `firmware/`, `src/`, `data/`, `manuscript/` |
| Syakila Nursyifa (Anggota) | Komponen & perakitan, kalibrasi & pengujian sensor, dokumentasi & repositori, membantu manuskrip | `hardware/`, `tests/`, `docs/` |

## 2. Aturan isi

| Folder | Aturan |
|---|---|
| `hardware/`, `firmware/` | Skematik, PCB, casing, dan kode ESP32 disimpan dengan riwayat versi (setiap perubahan = commit) |
| `data/raw/` | Data mentah **tidak diubah**. Koreksi dilakukan di kode |
| `docs/` | Protokol uji & kalibrasi, SOP, logbook, dokumen BM |
| `tests/` | Templat terisi + laporan otomatis |

**Tidak boleh di-commit:** lembar persetujuan responden, identitas responden, tanda tangan, NIP/NIM di dokumen publik, bukti pembayaran, kata sandi/token, dataset MEFAR.

## 3. Pesan commit (satu commit = satu fitur/pekerjaan)

| Awalan | Untuk | Contoh |
|---|---|---|
| `hw:` | skematik, PCB, casing | `hw: routing PCB modular rev A` |
| `fw:` | firmware ESP32 | `fw: penjadwalan non-blocking 3 sensor` |
| `feat:` | pipeline Python | `feat: fitur SCR pada GSR` |
| `data:` | data & metadata | `data: sesi S01–S05` |
| `test:` | kalibrasi & pengujian | `test: kalibrasi GSR 5 titik` |
| `docs:` | dokumen & manuskrip | `docs: lengkapi bagian metode` |
| `fix:` | perbaikan galat | `fix: alamat I2C MLX90614` |

## 4. Tag rilis per tahap

| Tag | Tahap | Syarat |
|---|---|---|
| `v0.0.1` | Struktur awal repositori | repo daring, CI hijau |
| `v0.1` | **Integrasi** | 3 sensor + Nextion terbaca simultan 240 s tanpa macet |
| `v0.2` | **Kalibrasi** | `tests/hasil/laporan_uji.md` lengkap, koefisien di firmware |
| `v1.0` | **Akhir** | data primer, model terevaluasi, manuskrip disubmit |

## 5. Alur kerja dua orang

1. Sebelum mulai bekerja: **Pull** (ambil perubahan terbaru).
2. Kerjakan di folder masing-masing (lihat tabel peran) untuk menghindari konflik.
3. Commit kecil & sering, lalu **Push**.
4. Untuk perubahan besar (mis. arsitektur firmware), buat *branch* + *Pull Request* agar anggota lain bisa meninjau.
