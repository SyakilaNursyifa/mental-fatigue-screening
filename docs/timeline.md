# Jadwal

Mengikuti slide "Jadwal & Pembagian Tugas" (UTS PSB II).

```mermaid
gantt
    title Jadwal Perangkat Skrining Mental Fatigue
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section Hardware
    Routing PCB & cetak casing        :active, h1, 2026-11-02, 14d
    Integrasi sensor + Nextion        :        h2, 2026-11-09, 14d
    Tag v0.1 integrasi                :milestone, m1, 2026-11-23, 0d
    Kalibrasi & uji akurasi           :        h3, 2026-11-23, 14d
    Tag v0.2 kalibrasi                :milestone, m2, 2026-12-07, 0d

    section Data & model
    Pengambilan data primer           :        d1, 2026-11-30, 21d
    Pelatihan & evaluasi model        :        d2, 2026-12-14, 14d
    Uji sistem end-to-end             :        d3, 2026-12-21, 14d

    section Publikasi
    Repositori GitHub (struktur awal) :done,   p0, 2026-11-08, 1d
    Draf manuskrip & repositori       :        p1, 2026-12-14, 28d
    Submit jurnal (tag v1.0)          :milestone, p2, 2027-01-18, 0d
```

| Minggu | Target terukur | Bukti di repo |
|---|---|---|
| Nov 1–2 | PCB di-*routing*, casing tercetak | `hardware/pcb/gerber/`, `hardware/casing/*.stl` |
| Nov 2–3 | 3 sensor + Nextion simultan | log uji di `docs/logbook.md`, tag `v0.1` |
| Nov 4–Des 1 | Kalibrasi & uji akurasi | `tests/hasil/laporan_uji.md`, tag `v0.2` |
| Des 1–3 | Data primer | `data/metadata.csv` |
| Des 3–4 | Model terevaluasi (target akurasi & F1 ≥ 0,70) | `tests/hasil/klasifikasi_ringkas.md` |
| Des 4–Jan 1 | Uji *end-to-end* | `tests/uji_end_to_end/uji_e2e.csv` |
| Jan 3–4 | Submit jurnal | tag `v1.0` |
