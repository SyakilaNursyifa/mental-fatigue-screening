// ============================================================================
//  config.h — konfigurasi perangkat skrining mental fatigue (ESP32)
//  Ubah nilai di sini saja; jangan menyebar angka "ajaib" di program utama.
// ============================================================================
#pragma once

// ----- Pin (sesuai Tabel 2.1.2 dokumen BM400) --------------------------------
#define PIN_I2C_SDA   21     // MAX30102 (0x57) + MLX90614 (0x5A) satu bus
#define PIN_I2C_SCL   22
#define PIN_GSR       34     // [ISI] pin ADC1 yang dipakai (GPIO32–39).
                             // JANGAN pakai pin ADC2: tidak bisa dibaca saat WiFi aktif.
#define PIN_NEX_RX    16     // RX2 ESP32  <- TX Nextion
#define PIN_NEX_TX    17     // TX2 ESP32  -> RX Nextion

// ----- Komunikasi ------------------------------------------------------------
#define SERIAL_BAUD   115200 // ke laptop (logger data)
#define NEX_BAUD      9600   // baud default Nextion
#define I2C_CLOCK_HZ  100000 // MLX90614 (SMBus) maksimal 100 kHz -> bus dikunci 100 kHz

// ----- MAX30102 (PPG) ----------------------------------------------------------
#define PPG_LED_POWER   0x1F // arus LED (0x00–0xFF); naikkan bila sinyal lemah
#define PPG_SAMPLE_AVG  4    // rerata 4 sampel
#define PPG_LED_MODE    2    // 2 = Red + IR
#define PPG_SAMPLE_RATE 400  // laju internal; efektif = 400 / 4 = 100 Hz
#define PPG_PULSE_WIDTH 411
#define PPG_ADC_RANGE   4096
#define PPG_FS_EFFECTIVE (PPG_SAMPLE_RATE / PPG_SAMPLE_AVG)

// ----- Penjadwalan non-blocking (millis) -----------------------------------
#define GSR_PERIOD_MS   50   // 20 Hz
#define TEMP_PERIOD_MS  1000 // 1 Hz (suhu kulit berubah lambat)
#define UI_PERIOD_MS    1000 // pembaruan progres di layar

// ----- Sesi pengukuran ---------------------------------------------------------
#define SESSION_SECONDS 240  // desain: 200–300 detik

// ----- Kalibrasi (isi dari keluaran src/calibration_report.py) --------------
// Konduktansi GSR [uS] = GSR_C0 + GSR_C1*mV + GSR_C2*mV^2
#define GSR_C0 0.0f          // [ISI]
#define GSR_C1 0.0f          // [ISI]
#define GSR_C2 0.0f          // [ISI]
// Suhu terkoreksi [C] = TEMP_GAIN * suhu_mentah + TEMP_OFFSET
#define TEMP_GAIN   1.0f     // [ISI]
#define TEMP_OFFSET 0.0f     // [ISI]

// ----- Nextion: nama halaman & ID komponen (samakan dengan proyek Nextion Editor)
#define NEX_PAGE_START   "pStart"   // [ISI]
#define NEX_PAGE_GUIDE   "pGuide"   // [ISI]
#define NEX_PAGE_ACQ     "pAcq"     // [ISI]
#define NEX_PAGE_RESULT  "pResult"  // [ISI]
#define NEX_OBJ_PROGRESS "jProg"    // progress bar di pAcq
#define NEX_OBJ_TIME     "tTime"    // teks sisa waktu di pAcq
#define NEX_OBJ_GSR      "tGsr"     // teks hasil di pResult
#define NEX_OBJ_TEMP     "tTemp"
#define NEX_OBJ_HR       "tHr"
#define NEX_OBJ_CAT      "tCat"
#define NEX_ID_BTN_START 2          // [ISI] ID tombol "Mulai" (centang "Send Component ID")
#define NEX_ID_BTN_STOP  3          // [ISI] ID tombol "Batal"
