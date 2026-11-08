# Skematik

Letakkan proyek KiCad di sini:

```
schematic/
├── mental-fatigue-screening.kicad_pro
├── mental-fatigue-screening.kicad_sch
└── mental-fatigue-screening_schematic.pdf   ← ekspor untuk dibaca tanpa KiCad
```

Daftar periksa sebelum commit:
- [ ] MAX30102 dan MLX90614 berbagi SDA/SCL (GPIO21/22) dengan *ground* bersama
- [ ] Resistor *pull-up* I2C hanya ada di satu tempat (cek modul; hindari *pull-up* paralel berlebihan)
- [ ] Keluaran GSR masuk ke pin **ADC1** (GPIO32–39)
- [ ] Nextion: TX↔RX disilang ke GPIO16/17, catu 5 V
- [ ] Kapasitor *bulk* di jalur 5 V keluaran TP4056
- [ ] Ekspor PDF sudah diperbarui
