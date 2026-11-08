# Spesifikasi & Arsitektur Sistem

Ringkasan teknis dari dokumen BM400 (Implementasi) dan presentasi UTS PSB II.

## 1. Tujuan

Alat **skrining awal** (bukan diagnosis) yang menilai indikasi kelelahan mental secara objektif dari sinyal fisiologis tangan selama 200–300 detik.

## 2. Parameter yang diukur

| Sensor | Parameter | Fitur |
|---|---|---|
| PPG — MAX30102 | Detak jantung (bpm), interval antardetak | HR, SDNN, RMSSD (ms) |
| GSR — elektroda plat | Konduktansi kulit (µS) | Rerata (SCL), puncak (SCR), *slope* |
| Suhu IR — MLX90614 | Suhu permukaan kulit telapak (°C), tanpa kontak | Rerata, *slope* |

## 3. Alur kerja

```mermaid
flowchart LR
    A["Letakkan tangan<br/>di area hand-placement"] --> B["Akuisisi PPG, GSR, suhu<br/>ESP32, 200–300 s"]
    B --> C["Pra-proses<br/>Butterworth, smoothing GSR"]
    C --> D["Segmentasi<br/>window 5 s"]
    D --> E["Ekstraksi fitur<br/>HR, SDNN, RMSSD, SCL, slope, suhu"]
    E --> F["Normalisasi<br/>terhadap baseline personal"]
    F --> G["Klasifikasi<br/>Random Forest (pembanding: fuzzy)"]
    G --> H["Hasil di<br/>layar Nextion"]
```

## 4. Alur tampilan Nextion

1. Layar pembuka: nama perangkat & tombol **Mulai**
2. Instruksi penempatan tangan dan jari
3. Akuisisi: indikator progres
4. Hasil: HR, RMSSD, GSR, suhu kulit, kategori tingkat *mental fatigue*
5. Simpan data / ulangi pengukuran

## 5. Catu daya

Dua baterai Li-ion 18650 paralel → TP4056 (pengisi daya + keluaran 5 V) → ESP32 & Nextion. Sensor I2C mendapat 3,3 V dari regulator ESP32. Step-up MT3608 tidak lagi dipakai.

| Uji | Target | Hasil BM400 |
|---|---|---|
| Tegangan keluaran 5 V | 5 V ± 5% | 5 V |
| Durasi operasi baterai | 1–2 jam | 1–2 jam |
| Pengisian daya | normal, tidak panas berlebih | normal, modul cukup panas |

## 6. Perbedaan rencana vs implementasi

| Aspek | Rencana awal | Implementasi | Alasan |
|---|---|---|---|
| Layar | TFT LCD 2,4" SPI | Nextion HMI (UART) | Nextion punya prosesor sendiri → beban grafis ESP32 berkurang |
| Sensor suhu | LM35 / DS18B20 | MLX90614 (IR) | Tanpa kontak, tidak dipengaruhi tekanan sentuh |
| Catu daya | TP4056 + MT3608 | TP4056 saja | TP4056 sudah menyediakan 5 V |
| Pengambilan keputusan | *Fuzzy logic* | Random Forest (fuzzy sebagai pembanding) | RF unggul pada studi deteksi *mental fatigue* berbasis sinyal fisiologis |
| Rangkaian | PCB bolong | PCB modular KiCad dengan *socket* | Sambungan lebih rapi, kuat, mudah diganti |

## 7. Permasalahan & solusi (status implementasi)

| Sub-blok | Masalah | Solusi | Di repo |
|---|---|---|---|
| Sensor | *Wiring* belum tepat | Rapikan, cek kontinuitas, pindah ke PCB modular | `hardware/` |
| Sensor | Komunikasi I2C gagal | I2C scanner, *ground* bersama, cek *pull-up*, bus 100 kHz | `firmware/i2c_scanner/`, `config.h` |
| Sensor | Pembacaan tidak stabil | *Bandpass* PPG, *smoothing* GSR, tutup sensor dari cahaya | `src/mfscreen/signal_proc.py` |
| Sensor | Pembacaan simultan gagal | Penjadwalan *non-blocking* `millis()` + *timestamp* | `firmware/mf_screening/` |
| Sensor | ADC GSR terganggu | Pin ADC1 + kalibrasi ADC | `config.h`, `tests/kalibrasi/` |
| Catu daya | ESP32 *reset* saat WiFi & layar aktif | Kapasitor *bulk* di jalur 5 V | `hardware/schematic/` |
| ML | Fitur belum distandardisasi (SVM gagal) | Standardisasi di dalam *pipeline*, fit hanya pada data latih | `src/mfscreen/models.py` |
| ML | EDA dimasukkan sebagai nilai mentah | Fitur EDA: SCL, jumlah & amplitudo SCR, *slope* | `src/mfscreen/signal_proc.py` |
| ML | Fitur informatif belum diketahui | *Feature importance* RF | `src/train_evaluate.py` |
| ML | Variasi antarindividu tinggi | Validasi LOSO + normalisasi baseline personal | `src/mfscreen/normalization.py` |
| ML | Dataset publik ≠ perangkat | MEFAR hanya untuk *pipeline*; model akhir dari data primer | `data/external/` |
| ML | Rencana fuzzy vs RF | Bandingkan keduanya pada data primer | `src/train_evaluate.py` |
