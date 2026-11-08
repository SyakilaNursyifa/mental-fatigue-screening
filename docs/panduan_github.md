# Panduan GitHub: dari Zip sampai Tautan Repositori

Untuk tim dua orang. **Ketua** membuat repositori, **anggota** diundang sebagai kolaborator.

---

## Langkah 0 — Persiapan (keduanya)

1. Buat akun di https://github.com. Pilih *username* yang profesional karena akan tercantum di manuskrip.
2. Pasang **GitHub Desktop** (https://desktop.github.com) dan masuk dengan akun masing-masing.
3. (Opsional) Ajukan **GitHub Education** dengan email kampus untuk fasilitas gratis tambahan.

## Langkah 1 — Isi penanda `[ISI...]` (ketua)

Ekstrak zip, buka foldernya di VS Code, tekan `Ctrl+Shift+F`, lalu cari `[ISI`. Minimal ganti dulu:

| Berkas | Yang diganti |
|---|---|
| `README.md`, `CITATION.cff`, `manuscript/manuskrip_draf.md` | `[ISI-USERNAME-GITHUB]` → *username* GitHub ketua |
| `firmware/mf_screening/config.h` | `PIN_GSR` sesuai pin ADC1 yang dipakai |

Penanda lain (jenis Nextion, protokol data, isi manuskrip) boleh diisi bertahap.

## Langkah 2 — Unggah ke GitHub (ketua, GitHub Desktop)

1. *File → Add local repository…* → pilih folder `mental-fatigue-screening`.
2. Muncul pesan *"This directory does not appear to be a Git repository"* → klik **create a repository**.
   - *Name*: `mental-fatigue-screening`
   - *Git ignore* & *License*: **None** (berkasnya sudah ada)
   - **Create repository**
3. Kolom *Summary* (kiri bawah): `chore: struktur awal repositori` → **Commit to main**.
4. **Publish repository** → centang **Keep this code private** → **Publish**.

<details>
<summary>Alternatif: lewat perintah git</summary>

Buat repo kosong di github.com (**+ → New repository**, nama `mental-fatigue-screening`, Private, tanpa README/.gitignore/license), lalu:

```bash
git init -b main
git add .
git commit -m "chore: struktur awal repositori"
git remote add origin https://github.com/USERNAME/mental-fatigue-screening.git
git push -u origin main
```
Gunakan *Personal Access Token* saat diminta kata sandi.
</details>

## Langkah 3 — Periksa di web

- [ ] README tampil dengan diagram (Mermaid tergambar otomatis) dan render casing.
- [ ] Folder `.github/` ikut terunggah.
- [ ] Tab **Actions** → centang hijau ✅ (uji otomatis lulus).
- [ ] Tidak ada berkas `.log` data responden, lembar persetujuan, atau bukti pembayaran.

## Langkah 4 — Rapikan halaman repo (ketua)

Ikon ⚙️ di samping **About**:
- *Description*: `Perangkat skrining mental fatigue berbasis PPG, GSR, dan suhu kulit dengan desain hand-placement portabel (ESP32) — Capstone Teknik Biomedis ITERA`
- *Topics*: `mental-fatigue` `biosignal` `esp32` `ppg` `gsr` `hrv` `random-forest` `biomedical-engineering`

## Langkah 5 — Undang anggota tim & pembimbing (ketua)

*Settings → Collaborators → Add people* → masukkan *username* anggota (dan pembimbing bila diminta). Anggota menerima undangan lewat email.

## Langkah 6 — Anggota mengambil repo

GitHub Desktop → *File → Clone repository* → pilih `mental-fatigue-screening` → **Clone**.

## Langkah 7 — Rilis pertama

Halaman repo → **Releases → Create a new release** → tag `v0.0.1`, judul `v0.0.1 — Struktur awal repositori`, deskripsi dari `CHANGELOG.md` → **Publish release**.

## Langkah 8 — Kerja harian (keduanya)

1. **Fetch/Pull origin** sebelum mulai.
2. Kerjakan di folder sesuai peran (`docs/sop_repositori.md`).
3. Isi *Summary* dengan format pesan commit → **Commit to main** → **Push origin**.
4. Setiap tahap selesai, buat rilis: `v0.1` (integrasi), `v0.2` (kalibrasi), `v1.0` (akhir).

## Langkah 9 — Tautan untuk laporan & manuskrip

```
https://github.com/USERNAME/mental-fatigue-screening
```

---

## ⚠️ Privasi & plagiarisme

| Situasi | Saran |
|---|---|
| Masih mengerjakan | Repo **Private**; dosen pembimbing diundang sebagai kolaborator |
| Butuh tautan publik untuk penilaian | **Public**, tetapi pindahkan `manuscript/manuskrip_draf.md` ke penyimpanan pribadi dulu (cek kemiripan jurnal dapat mendeteksi draf publik) |
| Artikel terbit | **Public** penuh, rilis `v1.0`, opsional DOI via Zenodo |

Mengubah visibilitas: *Settings → General → Danger Zone → Change repository visibility*.

### DOI permanen (opsional, repo harus Public)

1. Masuk https://zenodo.org dengan akun GitHub.
2. Menu *GitHub* → aktifkan `mental-fatigue-screening`.
3. Buat rilis baru di GitHub → Zenodo otomatis membuat DOI → cantumkan di manuskrip.
