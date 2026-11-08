# Hardware

| Folder/berkas | Isi | Format |
|---|---|---|
| `schematic/` | Skematik rangkaian | proyek KiCad (`.kicad_pro`, `.kicad_sch`) + ekspor PDF |
| `pcb/` | Layout PCB modular & berkas fabrikasi | `.kicad_pcb`, folder `gerber/`, ekspor PDF |
| `casing/` | Desain 3D casing *hand-placement* | `.stl` (cetak), berkas sumber CAD, render |
| `bom.csv` | Daftar komponen, harga rencana & realisasi | CSV |

## Diagram blok

```mermaid
flowchart LR
    subgraph tangan["Area hand-placement"]
        PPG["MAX30102<br/>PPG"]
        GSR["Elektroda plat<br/>+ modul GSR"]
        TMP["MLX90614<br/>suhu IR"]
    end
    PPG -- "I2C 0x57" --> ESP["ESP32"]
    TMP -- "I2C 0x5A" --> ESP
    GSR -- "ADC1" --> ESP
    ESP -- "UART2 GPIO16/17" --> NEX["Layar Nextion"]
    ESP -- "USB serial" --> PC["Laptop<br/>logger & ML"]
    BAT["2x Li-ion 18650"] --> TP["TP4056<br/>5 V"]
    TP --> ESP
    TP --> NEX
```

## Konfigurasi pin

| Komponen | Antarmuka | Pin komponen → ESP32 | Catu |
|---|---|---|---|
| MAX30102 (PPG) | I2C, alamat 0x57 | SDA → GPIO21, SCL → GPIO22 | 3,3 V |
| MLX90614 (suhu IR) | I2C, alamat 0x5A | SDA → GPIO21, SCL → GPIO22 | 3,3 V |
| Modul GSR + elektroda plat | Analog (ADC1) | OUT → **[ISI: GPIO ADC1, mis. GPIO34]** | 3,3 V |
| Layar Nextion | UART2 | TX Nextion → GPIO16 (RX2), RX Nextion → GPIO17 (TX2) | 5 V |
| TP4056 + Li-ion | Catu daya | B+/B− ke baterai; 5 V & GND ke sistem | – |

> **Koreksi dari BM400:** pada Tabel 2.1.2, baris sensor GSR tertulis "SDA → GPIO21, SCL → GPIO22". GSR adalah sensor analog, jadi pinnya adalah **satu pin ADC1** (GPIO32–39). Isi pin yang benar di tabel ini dan di `firmware/mf_screening/config.h`.

## Desain casing

![Render casing hand-placement](casing/render_casing.jpg)

Permukaan atas miring agar tangan dan layar mudah dijangkau saat perangkat di atas meja. Sisi kiri berisi layar Nextion dan tombol daya. Sisi kanan berupa cekungan telapak tangan yang memuat sensor PPG, dua elektroda GSR, dan jendela sensor MLX90614. Desain *hand-placement* dipilih karena tangan yang diam di atas perangkat mengurangi artefak gerakan dibanding gelang (*wristband*).

## Purwarupa saat ini

![Rangkaian percobaan di breadboard](../docs/img/purwarupa_breadboard.jpg)

## Aturan versi hardware

- Setiap revisi skematik/PCB disimpan sebagai commit dengan pesan `hw: ...` dan dicatat di `CHANGELOG.md`.
- Berkas Gerber yang dikirim ke pabrik PCB diberi nama folder sesuai versi, mis. `pcb/gerber/v1.0/`.
- Jangan unggah berkas cadangan otomatis KiCad (`*-backups/`, `*.lck`); sudah diabaikan oleh `.gitignore`.
