// ============================================================================
//  Perangkat Skrining Mental Fatigue — firmware akuisisi multimodal (ESP32)
//  PPG MAX30102 + GSR (ADC1) + suhu IR MLX90614 + layar Nextion (UART2)
//
//  Perbaikan terhadap masalah di dokumen BM400 (Tabel 2.2.3.1):
//   - Pembacaan simultan gagal  -> TANPA delay(); penjadwalan berbasis millis()
//                                  dan FIFO MAX30102 dikuras setiap loop.
//   - Komunikasi I2C gagal       -> bus dikunci 100 kHz (batas MLX90614),
//                                  status tiap sensor dilaporkan saat start.
//   - ADC GSR terganggu          -> pin ADC1 + analogReadMilliVolts() (terkalibrasi pabrik).
//   - Data tanpa waktu           -> setiap baris punya timestamp & nomor sampel.
//
//  Pustaka (Arduino Library Manager):
//   - "SparkFun MAX3010x Pulse and Proximity Sensor Library"
//   - "Adafruit MLX90614 Library" (+ "Adafruit BusIO")
//  Board: ESP32 Dev Module
//
//  Format keluaran Serial (115200), satu baris per sampel:
//   #SESSION,<id>,<fs_ppg>        awal sesi
//   P,<t_ms>,<n>,<ir>,<red>       PPG (n = nomor sampel, waktu sebenarnya = n / fs_ppg)
//   G,<t_ms>,<mV>                 GSR mentah (mV)
//   T,<t_ms>,<obj_C>,<amb_C>      suhu objek (kulit) & suhu sekitar
//   #END,<id>,<durasi_ms>,<nP>,<nG>,<nT>
//  Perintah dari laptop: 's' = mulai, 'x' = hentikan, 'i' = status sensor
// ============================================================================
#include <Wire.h>
#include "MAX30105.h"
#include <Adafruit_MLX90614.h>
#include "config.h"

MAX30105 ppg;
Adafruit_MLX90614 mlx;
bool ppgOk = false, mlxOk = false;

enum State { IDLE, RECORDING };
State state = IDLE;

uint32_t sessionId = 0;
uint32_t sessionStartMs = 0, lastGsrMs = 0, lastTempMs = 0, lastUiMs = 0;
uint32_t nPpg = 0, nGsr = 0, nTemp = 0;

// Ringkasan sederhana untuk ditampilkan di layar
double sumGsrUs = 0, sumTempC = 0;

// ---------------------------------------------------------------------------
//  Nextion helper: setiap perintah diakhiri 0xFF 0xFF 0xFF
// ---------------------------------------------------------------------------
void nexCmd(const String &cmd) {
  Serial2.print(cmd);
  Serial2.write(0xFF); Serial2.write(0xFF); Serial2.write(0xFF);
}
void nexPage(const char *page) { nexCmd(String("page ") + page); }
void nexText(const char *obj, const String &txt) { nexCmd(String(obj) + ".txt=\"" + txt + "\""); }
void nexVal(const char *obj, int v) { nexCmd(String(obj) + ".val=" + String(v)); }

// ---------------------------------------------------------------------------
float gsrToMicroSiemens(float mv) {
  return GSR_C0 + GSR_C1 * mv + GSR_C2 * mv * mv;
}
float correctTemp(float raw) {
  return TEMP_GAIN * raw + TEMP_OFFSET;
}

void reportStatus() {
  Serial.printf("#STATUS,ppg=%d,mlx=%d,gsr_pin=%d,i2c_hz=%lu\n",
                ppgOk, mlxOk, PIN_GSR, (unsigned long)I2C_CLOCK_HZ);
}

// ---------------------------------------------------------------------------
void startSession() {
  if (state == RECORDING) return;
  sessionId++;
  nPpg = nGsr = nTemp = 0;
  sumGsrUs = sumTempC = 0;
  if (ppgOk) ppg.clearFIFO();
  sessionStartMs = millis();
  lastGsrMs = lastTempMs = lastUiMs = sessionStartMs;
  state = RECORDING;
  Serial.printf("#SESSION,%lu,%d\n", (unsigned long)sessionId, PPG_FS_EFFECTIVE);
  nexPage(NEX_PAGE_ACQ);
}

void stopSession() {
  if (state != RECORDING) return;
  state = IDLE;
  uint32_t dur = millis() - sessionStartMs;
  Serial.printf("#END,%lu,%lu,%lu,%lu,%lu\n", (unsigned long)sessionId, (unsigned long)dur,
                (unsigned long)nPpg, (unsigned long)nGsr, (unsigned long)nTemp);

  // Tampilkan ringkasan. HR/HRV & kategori fatigue dihitung di laptop pada tahap ini;
  // klasifikasi di perangkat direncanakan pada v0.3 (lihat firmware/README.md).
  nexPage(NEX_PAGE_RESULT);
  nexText(NEX_OBJ_GSR, nGsr ? String(sumGsrUs / nGsr, 2) + " uS" : "-");
  nexText(NEX_OBJ_TEMP, nTemp ? String(sumTempC / nTemp, 1) + " C" : "-");
  nexText(NEX_OBJ_HR, "lihat laptop");
  nexText(NEX_OBJ_CAT, "-");
}

// ---------------------------------------------------------------------------
void handleSerial() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == 's') startSession();
    else if (c == 'x') stopSession();
    else if (c == 'i') reportStatus();
  }
}

// Kejadian sentuh Nextion: 0x65 <page> <component> <event> 0xFF 0xFF 0xFF
void handleNextion() {
  static uint8_t buf[7];
  static uint8_t idx = 0;
  while (Serial2.available()) {
    uint8_t b = Serial2.read();
    if (idx == 0 && b != 0x65) continue;
    buf[idx++] = b;
    if (idx == 7) {
      idx = 0;
      if (buf[4] == 0xFF && buf[5] == 0xFF && buf[6] == 0xFF && buf[3] == 0x00) {  // 0x00 = dilepas
        uint8_t comp = buf[2];
        if (comp == NEX_ID_BTN_START) startSession();
        else if (comp == NEX_ID_BTN_STOP) stopSession();
      }
    }
  }
}

// ---------------------------------------------------------------------------
void setup() {
  Serial.begin(SERIAL_BAUD);
  Serial2.begin(NEX_BAUD, SERIAL_8N1, PIN_NEX_RX, PIN_NEX_TX);

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(I2C_CLOCK_HZ);

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_GSR, ADC_11db);  // rentang ~0–3,1 V

  ppgOk = ppg.begin(Wire, I2C_CLOCK_HZ);
  if (ppgOk) {
    ppg.setup(PPG_LED_POWER, PPG_SAMPLE_AVG, PPG_LED_MODE,
              PPG_SAMPLE_RATE, PPG_PULSE_WIDTH, PPG_ADC_RANGE);
  }
  mlxOk = mlx.begin();
  Wire.setClock(I2C_CLOCK_HZ);  // pastikan tetap 100 kHz setelah inisialisasi pustaka

  reportStatus();
  nexPage(NEX_PAGE_START);
}

void loop() {
  handleSerial();
  handleNextion();
  if (state != RECORDING) return;

  const uint32_t now = millis();
  const uint32_t t = now - sessionStartMs;

  // 1) PPG — kuras FIFO MAX30102 (non-blocking)
  if (ppgOk) {
    ppg.check();
    while (ppg.available()) {
      uint32_t ir = ppg.getFIFOIR();
      uint32_t red = ppg.getFIFORed();
      ppg.nextSample();
      Serial.printf("P,%lu,%lu,%lu,%lu\n", (unsigned long)t, (unsigned long)nPpg,
                    (unsigned long)ir, (unsigned long)red);
      nPpg++;
    }
  }

  // 2) GSR — 20 Hz
  if (now - lastGsrMs >= GSR_PERIOD_MS) {
    lastGsrMs += GSR_PERIOD_MS;
    uint32_t mv = analogReadMilliVolts(PIN_GSR);
    Serial.printf("G,%lu,%lu\n", (unsigned long)t, (unsigned long)mv);
    sumGsrUs += gsrToMicroSiemens((float)mv);
    nGsr++;
  }

  // 3) Suhu kulit — 1 Hz
  if (mlxOk && now - lastTempMs >= TEMP_PERIOD_MS) {
    lastTempMs += TEMP_PERIOD_MS;
    float obj = mlx.readObjectTempC();
    float amb = mlx.readAmbientTempC();
    Serial.printf("T,%lu,%.2f,%.2f\n", (unsigned long)t, obj, amb);
    sumTempC += correctTemp(obj);
    nTemp++;
  }

  // 4) Progres di layar — 1 Hz
  if (now - lastUiMs >= UI_PERIOD_MS) {
    lastUiMs += UI_PERIOD_MS;
    const uint32_t total = SESSION_SECONDS * 1000UL;
    const uint32_t tc = (t < total) ? t : total;
    nexVal(NEX_OBJ_PROGRESS, (int)(tc * 100UL / total));
    nexText(NEX_OBJ_TIME, String((unsigned long)((total - tc) / 1000UL)) + " s");
  }

  if (t >= SESSION_SECONDS * 1000UL) stopSession();
}
