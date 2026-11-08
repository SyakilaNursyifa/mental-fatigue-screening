# Dataset eksternal: MEFAR

Dipakai sebagai *proof-of-concept* pipeline sebelum data primer tersedia. **Jangan di-commit.**

| Item | Keterangan |
|---|---|
| Nama | MEFAR — Neurophysiological and biosignal data for investigating occupational mental fatigue |
| Unduh | https://data.mendeley.com/datasets/z3g26tphnv |
| Lisensi | CC BY 4.0 (wajib sitasi) |
| Isi | 23 partisipan, sesi pagi & sore; sinyal EEG, BVP, EDA, HR, TEMP, ACC; versi olahan 1/32/64 Hz (MEFAR_DOWN/MID/UP) |
| Label | Chalder Fatigue Scale; skor ≥ 12 = mental fatigue positif |
| Sitasi | S. Derdiyok, F. Patlar Akbulut, C. Catal, *Data in Brief*, vol. 52, 109896, 2023, doi:10.1016/j.dib.2023.109896 |

Letakkan berkas hasil unduhan di `data/external/MEFAR/`. Eksperimen awal (akurasi RF 53,05%) ada di `notebooks/01_mefar_baseline.ipynb`.

> Perbedaan penting dengan perangkat ini: MEFAR direkam dengan sensor pergelangan tangan dan protokol berbeda, sehingga model akhir **harus** dilatih ulang dengan data primer.
