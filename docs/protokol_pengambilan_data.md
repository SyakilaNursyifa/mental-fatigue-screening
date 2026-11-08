# Protokol Pengambilan Data Primer

> Bagian bertanda `[ISI]` ditetapkan bersama dosen pembimbing sebelum pengambilan data dimulai.

## 1. Etika & persetujuan

- Setiap responden menandatangani lembar persetujuan (*informed consent*) sebelum pengukuran.
- Lembar persetujuan **disimpan fisik/arsip tim**, tidak diunggah ke GitHub.
- Responden diberi ID anonim `S01`, `S02`, … Tabel kunci ID ↔ identitas dipegang ketua tim saja.
- Responden boleh berhenti kapan saja tanpa konsekuensi.

## 2. Responden

| Item | Ketentuan |
|---|---|
| Jumlah | [ISI] (mis. ≥ 10 orang untuk validasi LOSO) |
| Kriteria inklusi | [ISI] mis. mahasiswa sehat, usia 18–25 tahun |
| Kriteria eksklusi | [ISI] mis. gangguan kardiovaskular, konsumsi kafein < 2 jam sebelum sesi, kurang tidur ekstrem |
| Waktu sesi | [ISI] pagi/sore, dicatat otomatis di `metadata.csv` |

## 3. Alur satu sesi

```mermaid
sequenceDiagram
    participant R as Responden
    participant P as Peneliti
    participant A as Perangkat + laptop
    P->>R: Penjelasan & lembar persetujuan
    R->>R: Duduk tenang [ISI] menit
    P->>R: VAS kelelahan (pra)
    R->>A: Tangan di area hand-placement
    A-->>P: Rekam fase "baseline" 240 s
    P->>R: Tugas kognitif [ISI: jenis & durasi]
    P->>R: VAS kelelahan (pasca)
    R->>A: Tangan di area hand-placement
    A-->>P: Rekam fase "post" 240 s
    P->>P: Catat gangguan di kolom notes
```

**Tugas kognitif:** [ISI] pilih satu dan tetapkan durasinya, mis. *N-back*, *Stroop*, atau aritmetika mental. Gunakan tugas dan durasi yang sama untuk semua responden.

**VAS:** garis 100 mm dari "tidak lelah sama sekali" (0) sampai "sangat lelah" (100). Responden menandai posisi, peneliti mengukur dalam mm.

## 4. Perintah perekaman

```bash
# fase baseline
python src/serial_logger.py --port COM5 --subject S01 --phase baseline --vas 20
# fase post (setelah tugas kognitif)
python src/serial_logger.py --port COM5 --subject S01 --phase post --vas 55 --task nback
```

Logger menyimpan `data/raw/S01/S01_<fase>_<waktu>.log` dan menambahkan satu baris ke `data/metadata.csv`.

## 5. Pelabelan

| Fase | Label |
|---|---|
| `baseline` | 0 (tidak lelah) — juga dipakai sebagai **baseline personal** untuk normalisasi |
| `post` | 1 bila VAS_post − VAS_baseline ≥ [ISI, default 10 mm]; selain itu 0 |

## 6. Daftar periksa sebelum merekam

- [ ] Baterai terisi / perangkat tersambung USB
- [ ] `i` di Serial Monitor menunjukkan `ppg=1,mlx=1`
- [ ] Ruangan tenang, suhu ruang dicatat di `notes`
- [ ] Tangan responden kering dan bersih (tanpa *hand sanitizer* < 10 menit)
- [ ] Sensor PPG tertutup dari cahaya luar
- [ ] Responden diminta tidak bergerak dan tidak berbicara selama rekaman
