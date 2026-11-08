// I2C scanner — memastikan MAX30102 (0x57) dan MLX90614 (0x5A) terdeteksi di bus yang sama.
// Jalankan ini lebih dulu setiap kali wiring/PCB berubah.
#include <Wire.h>

#define PIN_I2C_SDA 21
#define PIN_I2C_SCL 22

void setup() {
  Serial.begin(115200);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(100000);
  delay(500);
}

void loop() {
  Serial.println("Memindai bus I2C...");
  bool found57 = false, found5A = false;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("  ditemukan 0x%02X\n", addr);
      if (addr == 0x57) found57 = true;
      if (addr == 0x5A) found5A = true;
    }
  }
  Serial.printf("MAX30102 (0x57): %s | MLX90614 (0x5A): %s\n\n",
                found57 ? "OK" : "TIDAK ADA", found5A ? "OK" : "TIDAK ADA");
  delay(3000);
}
