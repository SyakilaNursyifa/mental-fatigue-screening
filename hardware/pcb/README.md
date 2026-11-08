# PCB

Pendekatan **modular**: ESP32 dan setiap modul sensor dipasang lewat konektor *socket* sehingga dapat dilepas dan diganti tanpa menyolder ulang.

```
pcb/
├── mental-fatigue-screening.kicad_pcb
├── mental-fatigue-screening_pcb.pdf
└── gerber/
    └── v1.0/          ← berkas yang dikirim ke pabrik PCB
```

| Status | Tahap |
|---|---|
| Sedang | Penempatan komponen & *routing* |
| Rencana | DRC, ekspor Gerber, fabrikasi, perakitan, uji kontinuitas |

Catat ukuran papan, jumlah lapisan, dan vendor fabrikasi di `docs/logbook.md`.
