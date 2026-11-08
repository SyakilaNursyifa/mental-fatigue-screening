# Firmware ESP32

| Sketch | Kegunaan |
|---|---|
| `i2c_scanner/` | Cek cepat bahwa MAX30102 (0x57) dan MLX90614 (0x5A) terdeteksi di bus I2C |
| `mf_screening/` | Akuisisi simultan PPG + GSR + suhu, kirim data ke laptop, tampilkan progres & ringkasan di Nextion |

> ⚠️ Kode ini **belum dikompilasi/diuji di perangkat**. Uji di Arduino IDE terlebih dulu, lalu catat hasilnya di `docs/logbook.md`.

## 1. Persiapan Arduino IDE

1. *Boards Manager* → pasang **esp32 by Espressif Systems** → pilih board **ESP32 Dev Module**.
2. *Library Manager* → pasang:
   - **SparkFun MAX3010x Pulse and Proximity Sensor Library**
   - **Adafruit MLX90614 Library** (setujui pemasangan **Adafruit BusIO**)
3. Buka `mf_screening/mf_screening.ino`. Berkas `config.h` ikut terbuka sebagai tab.

## 2. Urutan uji yang disarankan

1. Unggah `i2c_scanner` → Serial Monitor 115200 → kedua alamat harus `OK`.
2. Isi `PIN_GSR` di `config.h` sesuai pin ADC1 yang benar-benar dipakai.
3. Unggah `mf_screening` → Serial Monitor → ketik `i` (status sensor) lalu `s` (mulai sesi).
4. Pastikan muncul baris `P,`, `G,`, `T,` secara bergantian tanpa macet selama 240 detik.
5. Untuk menyimpan data ke CSV gunakan logger di laptop: `python src/serial_logger.py --port COM5 --subject S01 --phase baseline` (lihat `docs/protokol_pengambilan_data.md`).

## 3. Arsitektur program

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RECORDING: 's' dari laptop / tombol Mulai (Nextion)
    RECORDING --> IDLE: 'x' / tombol Batal / waktu sesi habis
    state RECORDING {
        [*] --> loop
        loop --> PPG: setiap loop, kuras FIFO (100 Hz)
        loop --> GSR: tiap 50 ms (20 Hz)
        loop --> Suhu: tiap 1000 ms (1 Hz)
        loop --> Layar: tiap 1000 ms (progres)
    }
```

Tidak ada `delay()` di `loop()`. Setiap sensor punya jadwalnya sendiri berbasis `millis()`, sehingga pembacaan satu sensor tidak menghambat sensor lain. Masalah inilah yang membuat pembacaan simultan gagal pada dokumen BM400.

## 4. Protokol data serial

| Baris | Arti |
|---|---|
| `#STATUS,ppg=1,mlx=1,gsr_pin=34,i2c_hz=100000` | status inisialisasi sensor |
| `#SESSION,<id>,<fs_ppg>` | awal sesi; `fs_ppg` = laju PPG efektif (Hz) |
| `P,<t_ms>,<n>,<ir>,<red>` | sampel PPG ke-`n`. Waktu sebenarnya = `n / fs_ppg` (FIFO dikirim berkelompok) |
| `G,<t_ms>,<mV>` | GSR mentah dalam milivolt |
| `T,<t_ms>,<obj_C>,<amb_C>` | suhu kulit (objek) dan suhu sekitar |
| `#END,<id>,<durasi_ms>,<nP>,<nG>,<nT>` | akhir sesi + jumlah sampel tiap sensor |

## 5. Catatan teknis

| Topik | Keputusan |
|---|---|
| Kecepatan I2C | 100 kHz, karena MLX90614 (SMBus) tidak mendukung *fast mode* 400 kHz |
| ADC GSR | Pin ADC1 + `analogReadMilliVolts()` agar memakai kalibrasi pabrik ESP32 |
| Konversi GSR → µS | Koefisien polinomial dari kalibrasi resistor presisi (`tests/kalibrasi/`) |
| Nextion | Nama halaman/objek dan ID tombol di `config.h` **harus sama** dengan proyek Nextion Editor |
| Catu daya | Tambah kapasitor *bulk* di jalur 5 V bila ESP32 *reset* saat layar & WiFi aktif |

## 6. Peta jalan firmware

| Versi | Target |
|---|---|
| v0.1 | Akuisisi simultan stabil 240 detik + logger CSV *(sketch ini)* |
| v0.2 | Koefisien kalibrasi GSR & suhu terpasang di `config.h` |
| v0.3 | Ekstraksi fitur + klasifikasi di perangkat (ekspor model, mis. dengan `micromlgen`/`m2cgen`, atau aturan *fuzzy*), kategori tampil di Nextion |
