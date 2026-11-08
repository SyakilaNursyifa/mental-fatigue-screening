# Perangkat Skrining Mental *Fatigue* Berbasis Multimodal Biosignal dengan Desain *Hand-Placement* Portabel

![Status](https://img.shields.io/badge/status-purwarupa%20v0.0.1-orange)
![MCU](https://img.shields.io/badge/MCU-ESP32-blue)
![Sensor](https://img.shields.io/badge/sensor-PPG%20%7C%20GSR%20%7C%20suhu%20IR-teal)
![Lisensi](https://img.shields.io/badge/lisensi%20kode-MIT-green)

*Capstone Design* — Perancangan Sistem Biomedis · Program Studi Teknik Biomedis, Institut Teknologi Sumatera

<p align="center"><img src="hardware/casing/render_casing.jpg" alt="Render casing hand-placement" width="480"></p>

Alat **skrining awal (bukan diagnosis)** yang menilai indikasi kelelahan mental secara objektif dari tiga sinyal fisiologis tangan dalam 200–300 detik:

| Sensor | Mengukur | Fitur |
|---|---|---|
| PPG · MAX30102 | Detak jantung & interval antardetak | HR (bpm), SDNN, RMSSD (ms) |
| GSR · elektroda plat | Konduktansi kulit (µS) | rerata, puncak, *slope* |
| Suhu IR · MLX90614 | Suhu kulit telapak (°C), tanpa kontak | rerata, *slope* |

> **English summary.** A low-cost ESP32-based screening device that acquires PPG, galvanic skin response, and infrared skin temperature from a resting hand, normalizes features to each user's personal baseline, and classifies mental fatigue with Random Forest (fuzzy baseline as comparator), validated with leave-one-subject-out cross-validation.

---

## Draf manuskrip

**Judul sementara:** *Development of a Multimodal Biosignal-Based Mental Fatigue Screening Device with a Portable Hand-Placement Design*

**Kontribusi penelitian**
1. **Perangkat terintegrasi berbiaya rendah** — PPG, GSR, dan suhu kulit IR dalam satu *casing hand-placement* berbasis ESP32 dengan layar mandiri.
2. **Normalisasi *baseline* personal** — mengurangi pengaruh variasi fisiologis antarindividu pada klasifikasi.
3. **Validasi dua tingkat** — akurasi sensor terhadap alat standar dan performa klasifikasi pada data primer.

**Target jurnal:** MALCOM (SINTA 3) · alternatif Medika Teknika (SINTA 3)
📄 [`manuscript/manuskrip_draf.md`](manuscript/manuskrip_draf.md)

---

## Alur sistem

```mermaid
flowchart LR
    A["Letakkan tangan"] --> B["Akuisisi ESP32<br/>PPG · GSR · suhu"]
    B --> C["Pra-proses<br/>Butterworth, smoothing"]
    C --> D["Window 5 s<br/>ekstraksi fitur"]
    D --> E["Normalisasi<br/>baseline personal"]
    E --> F["Random Forest<br/>(pembanding: fuzzy)"]
    F --> G["Hasil di<br/>layar Nextion"]
```

## Progres

| Status | Pekerjaan |
|---|---|
| ✅ Sudah | Studi literatur & konsep · spesifikasi, arsitektur & pemilihan komponen · skematik (ESP32, MAX30102, MLX90614, GSR, Nextion, TP4056) · desain 3D casing · sensor dicoba individual dengan ESP32 |
| 🟡 Sedang | PCB modular (penempatan & *routing*) · *pipeline* ML diuji pada dataset publik MEFAR · kalibrasi sensor |
| 🔴 Rencana | Fabrikasi PCB & cetak casing · integrasi 3 sensor + Nextion · uji akurasi vs alat standar · data primer · pelatihan model · uji *end-to-end* |

---

## Struktur repositori

```
mental-fatigue-screening/
├── README.md
├── docs/                    dokumen BM, SOP, logbook, protokol
│   ├── spesifikasi_sistem.md
│   ├── protokol_kalibrasi_pengujian.md
│   ├── protokol_pengambilan_data.md
│   ├── sop_repositori.md
│   ├── timeline.md · logbook.md · panduan_github.md
│   └── bm/                  dokumen BM resmi (tanpa data pribadi)
├── hardware/
│   ├── schematic/           skematik KiCad
│   ├── pcb/                 layout & gerber
│   ├── casing/              model 3D (.stl) & render
│   └── bom.csv              daftar komponen & anggaran
├── firmware/                kode ESP32
│   ├── mf_screening/        akuisisi simultan non-blocking + Nextion
│   └── i2c_scanner/
├── data/
│   ├── raw/                 data mentah sensor (tidak diubah)
│   ├── processed/           fitur & label
│   └── metadata.csv
├── notebooks/               eksplorasi & ML
├── src/                     pipeline Python
│   ├── mfscreen/            pustaka: sinyal, fitur, normalisasi, model, kalibrasi
│   ├── serial_logger.py     rekam sesi dari ESP32
│   ├── extract_features.py  log → fitur per window
│   ├── train_evaluate.py    RF vs fuzzy, LOSO
│   └── calibration_report.py
├── tests/                   data & hasil uji
│   ├── kalibrasi/ · uji_akurasi/ · uji_keandalan/ · uji_end_to_end/
│   ├── hasil/               laporan otomatis
│   └── unit/                uji otomatis kode
└── manuscript/              draf artikel
```

---

## Mulai cepat

```bash
pip install -r requirements.txt
pytest -q tests/unit                       # semua uji harus lulus

# 1) Rekam data dari perangkat (lihat docs/protokol_pengambilan_data.md)
python src/serial_logger.py --port COM5 --subject S01 --phase baseline --vas 20
python src/serial_logger.py --port COM5 --subject S01 --phase post --vas 55 --task nback

# 2) Fitur & klasifikasi
python src/extract_features.py
python src/train_evaluate.py               # hasil: tests/hasil/klasifikasi_ringkas.md

# 3) Kalibrasi & uji sensor (isi templat di tests/ dulu)
python src/calibration_report.py           # hasil: tests/hasil/laporan_uji.md
```

Firmware: lihat [`firmware/README.md`](firmware/README.md).

## Tahapan rilis

| Tag | Tahap |
|---|---|
| `v0.0.1` | Struktur awal repositori |
| `v0.1` | Integrasi 3 sensor + Nextion |
| `v0.2` | Kalibrasi selesai |
| `v1.0` | Versi akhir (data primer, model, manuskrip disubmit) |

---

## Tim

| Nama | Peran |
|---|---|
| Rifdah Dwi Nabillah | Ketua — koordinasi, integrasi *hardware–software*, akuisisi data, ML, manuskrip |
| Syakila Nursyifa | Anggota — komponen & perakitan, kalibrasi & pengujian sensor, dokumentasi & repositori |

**Dosen pembimbing:** Rosita Wati, S.Pd., M.Sc.

## Lisensi & sitasi

- Kode (firmware & Python): [MIT](LICENSE)
- Desain perangkat keras & dokumentasi: [ISI: mis. CC BY 4.0]
- Dataset MEFAR milik penyedianya (CC BY 4.0), tidak didistribusikan ulang di sini

Gunakan tombol **Cite this repository** (dari [`CITATION.cff`](CITATION.cff)).
