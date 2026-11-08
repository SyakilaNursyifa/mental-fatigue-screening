# Pengembangan Perangkat Skrining Mental *Fatigue* Berbasis Multimodal Biosignal dengan Desain *Hand-Placement* Portabel

*Development of a Multimodal Biosignal-Based Mental Fatigue Screening Device with a Portable Hand-Placement Design*

> \*\*Status:\*\* Draf v0.1 — 8 November 2026
> \*\*Target jurnal:\*\* MALCOM — \*Indonesian Journal of Machine Learning and Computer Science\* (SINTA 3) · alternatif: \*Medika Teknika — Jurnal Teknik Elektromedik Indonesia\* (SINTA 3)
> Teks bertanda `\[ISI: ...]` wajib dilengkapi. Angka hasil data primer \*\*jangan\*\* diisi sebelum pengujian selesai.

**Rifdah Dwi Nabillah**¹, **Syakila Nursyifa**¹, **Rosita Wati**¹

¹ Program Studi Teknik Biomedis, Institut Teknologi Sumatera, Lampung Selatan, Indonesia
Korespondensi: \[ISI: email penulis korespondensi]

\---

## Daftar pekerjaan penulis (hapus sebelum submit)

* \[ ] Unduh *template* MALCOM, sesuaikan bahasa (Indonesia/Inggris), gaya sitasi, dan batas halaman
* \[ ] Konfirmasi urutan \& daftar penulis dengan dosen pembimbing
* \[ ] Lengkapi tinjauan pustaka (rujukan 5–10 tahun terakhir)
* \[ ] Isi Bagian 3.2–3.5 setelah kalibrasi, uji akurasi, dan data primer selesai
* \[ ] Salin gambar/tabel dari `tests/hasil/` ke `manuscript/figures/`

\---

## Abstrak

Kelelahan mental (*mental fatigue*) umumnya dinilai secara subjektif melalui kuesioner atau skala analog visual (VAS), sehingga dibutuhkan alat skrining yang objektif, murah, dan mudah digunakan. Penelitian ini mengembangkan perangkat skrining *mental fatigue* portabel berbasis ESP32 yang mengakuisisi tiga sinyal fisiologis dari tangan secara simultan, yaitu *photoplethysmography* (PPG, MAX30102), *galvanic skin response* (GSR), dan suhu kulit inframerah (MLX90614), dalam satu *casing hand-placement* dengan layar Nextion mandiri. Sinyal direkam selama 200–300 detik, difilter, disegmentasi, lalu diekstraksi menjadi fitur detak jantung, variabilitas detak jantung (SDNN, RMSSD), tingkat dan respons konduktansi kulit, serta suhu kulit. Fitur dinormalisasi terhadap *baseline* personal untuk mengurangi variasi antarindividu, kemudian diklasifikasikan dengan *Random Forest* dan dibandingkan dengan metode *fuzzy*. Validasi dilakukan pada dua tingkat: akurasi sensor terhadap alat standar dan performa klasifikasi pada data primer dengan validasi *leave-one-subject-out* (LOSO). Hasil kalibrasi menunjukkan \[ISI]. Pada data primer \[ISI: n] responden, model terbaik mencapai akurasi \[ISI] dan F1 \[ISI]. \[ISI: satu kalimat implikasi].

**Kata kunci:** *mental fatigue*; *photoplethysmography*; *galvanic skin response*; variabilitas detak jantung; *Random Forest*

## *Abstract*

\[ISI: terjemahan abstrak — tulis setelah versi Indonesia final]

***Keywords:*** *mental fatigue; photoplethysmography; galvanic skin response; heart rate variability; Random Forest*

\---

## 1\. Pendahuluan

Kelelahan mental merupakan kondisi kompleks yang muncul akibat aktivitas kognitif berkepanjangan dan dapat menurunkan kinerja serta kewaspadaan \[ISI: rujukan dampak *mental fatigue* pada kinerja/keselamatan]. Penilaian yang paling umum masih bersifat subjektif, misalnya kuesioner dan skala analog visual (VAS). Penilaian subjektif mudah dilakukan, tetapi bergantung pada persepsi responden dan sulit dipakai untuk pemantauan berulang.

Perubahan kondisi mental tercermin pada aktivitas sistem saraf otonom yang dapat diukur secara non-invasif. Variabilitas detak jantung (HRV) telah dibandingkan dengan VAS sebagai indikator objektif *mental fatigue* \[3], dan kombinasi fitur HRV dengan aktivitas elektrodermal (EDA) terbukti informatif untuk mengukur beban kerja mental \[4]. Karena kelelahan mental tidak dapat direpresentasikan oleh satu parameter saja, pemantauan berbasis kombinasi sinyal kardiovaskular, elektrodermal, dan suhu kulit banyak dikembangkan pada perangkat portabel \[1].

Sebagian besar perangkat tersebut berbentuk gelang (*wristband*) yang rentan terhadap artefak gerakan, padahal kualitas kontak sensor dengan kulit merupakan faktor penting dalam perancangan sensor yang dikenakan atau disentuh pengguna \[7]. Desain *hand-placement*, yaitu tangan diletakkan diam di atas perangkat selama pengukuran, berpotensi mengurangi artefak tersebut sekaligus membuat posisi sensor lebih konsisten antar-pengukuran.

Dari sisi pengambilan keputusan, *fuzzy logic* telah digunakan untuk menggabungkan data HR, HRV, dan EDA dalam penilaian beban kognitif \[2], sedangkan pada deteksi *mental fatigue* berbasis sinyal fisiologis, *Random Forest* memberikan performa terbaik dibandingkan SVM, KNN, *decision tree*, dan *gradient boosting* \[6]. Tantangan utama yang tersisa adalah variasi fisiologis antarindividu yang tinggi: nilai HR atau konduktansi kulit seseorang yang "normal" dapat setara dengan nilai "lelah" pada orang lain.

Penelitian ini mengembangkan perangkat skrining *mental fatigue* berbasis multimodal biosignal dengan desain *hand-placement* portabel. **Kontribusi** penelitian ini adalah:

1. **Perangkat terintegrasi berbiaya rendah** yang menggabungkan PPG, GSR, dan suhu kulit inframerah dalam satu *casing hand-placement* berbasis ESP32 dengan layar mandiri.
2. **Normalisasi *baseline* personal** untuk mengurangi pengaruh variasi fisiologis antarindividu pada klasifikasi.
3. **Validasi dua tingkat**, yaitu akurasi sensor terhadap alat standar dan performa klasifikasi pada data primer.

\---

## 2\. Metode

### 2.1 Arsitektur Sistem

Sistem terdiri atas submodul sensor, pemrosesan data, klasifikasi, tampilan, dan catu daya (**Gambar 1**). Pengguna meletakkan tangan pada area *hand-placement*, ESP32 mengakuisisi tiga sinyal secara simultan, sinyal diolah dan diklasifikasikan, lalu hasil skrining ditampilkan pada layar Nextion.

> \*\*Gambar 1.\*\* Diagram blok sistem. \[ISI: ekspor diagram dari `hardware/README.md`]
> \*\*Gambar 2.\*\* Desain 3D \*casing hand-placement\*. (`hardware/casing/render\_casing.jpg`)

### 2.2 Perangkat Keras

**Tabel 1.** Komponen dan antarmuka

|Komponen|Fungsi|Antarmuka|Catu|
|-|-|-|-|
|ESP32 DevKit V1|Mikrokontroler|–|5 V|
|MAX30102|PPG: HR \& interval antardetak|I2C (0x57), GPIO21/22|3,3 V|
|MLX90614|Suhu kulit telapak tanpa kontak|I2C (0x5A), GPIO21/22|3,3 V|
|Modul GSR + elektroda plat|Konduktansi kulit|ADC1 (GPIO \[ISI])|3,3 V|
|Nextion HMI \[ISI: tipe]|Antarmuka pengguna|UART2 (GPIO16/17)|5 V|
|TP4056 + 2× Li-ion 18650|Pengisi daya \& sumber 5 V|–|–|

MAX30102 dan MLX90614 berbagi satu bus I2C karena alamatnya berbeda. Bus dioperasikan pada 100 kHz menyesuaikan batas antarmuka SMBus MLX90614. Layar Nextion dipilih menggantikan TFT SPI karena memiliki prosesor dan memori sendiri, sehingga ESP32 cukup mengirim perintah teks dan dapat difokuskan pada akuisisi sinyal. Rangkaian diwujudkan pada PCB modular berbasis konektor *socket*. Rincian biaya terdapat pada `hardware/bom.csv`.

### 2.3 Firmware dan Akuisisi

Firmware menggunakan penjadwalan *non-blocking* berbasis `millis()`: FIFO MAX30102 dibaca setiap siklus (laju efektif 100 Hz), GSR dicuplik 20 Hz melalui `analogReadMilliVolts()`, dan suhu 1 Hz. Setiap sampel diberi *timestamp* dan dikirim ke laptop melalui serial. Satu sesi pengukuran berlangsung \[ISI: 240] detik.

### 2.4 Kalibrasi dan Uji Akurasi Sensor

**Tabel 2.** Standar pembanding dan kriteria keberhasilan

|Parameter|Alat pembanding|Titik ukur|Pengulangan|Evaluasi|Kriteria|
|-|-|-|-|-|-|
|HR|Oksimeter jari komersial|Istirahat \& setelah aktivitas ringan (±60–120 bpm)|10 responden × 3 × 2 kondisi|MAE, MAPE, Bland–Altman|≤ ±10% atau ±5 bpm|
|Suhu kulit|Termometer digital terkalibrasi|30, 33, 36, 39 °C + kulit telapak|5 per titik; 10 responden|Bias, MAE|≤ ±0,5 °C|
|Konduktansi (GSR)|Resistor presisi 1% + multimeter|100 kΩ–2,2 MΩ (≈0,45–10 µS)|10 per nilai|Error %, R²|Error ≤ 10%; R² ≥ 0,95|
|Waktu respons|*Timestamp* firmware|Akhir akuisisi → hasil tampil|10|Rerata ± SD|≤ 5 s|
|*Repeatability*|Pengukuran ulang|Pengguna \& kondisi sama|5 per responden|CV|≤ 5%|

Konversi keluaran GSR (mV) ke konduktansi (µS) diperoleh dari regresi polinomial terhadap konduktansi resistor acuan (G = 1/R). Koefisien koreksi suhu diperoleh dari regresi linear terhadap termometer acuan. Kedua koefisien disimpan di firmware.

### 2.5 Pengambilan Data Primer

Sebanyak \[ISI] responden yang memenuhi kriteria \[ISI] mengikuti protokol berikut setelah menandatangani lembar persetujuan: (1) istirahat \[ISI] menit, (2) pengisian VAS kelelahan (0–100 mm), (3) perekaman fase *baseline*, (4) tugas kognitif \[ISI: jenis dan durasi], (5) pengisian VAS kembali, dan (6) perekaman fase *post*. Fase *baseline* diberi label 0; fase *post* diberi label 1 bila kenaikan VAS ≥ \[ISI: 10] mm.

### 2.6 Pengolahan Sinyal dan Ekstraksi Fitur

Sinyal PPG difilter *Butterworth bandpass* 0,5–4 Hz, lalu puncak denyut dideteksi dengan jarak minimum 0,33 s. Interval antardetak (IBI) di luar 0,33–1,5 s atau menyimpang > 25% dari median dibuang. Fitur HRV domain waktu dihitung sebagai:

$$\\mathrm{SDNN}=\\sqrt{\\frac{1}{N-1}\\sum\_{i=1}^{N}(RR\_i-\\overline{RR})^2},\\qquad \\mathrm{RMSSD}=\\sqrt{\\frac{1}{N-1}\\sum\_{i=1}^{N-1}(RR\_{i+1}-RR\_i)^2}$$

Sinyal GSR dihaluskan dengan *low-pass* 1 Hz untuk memperoleh tingkat konduktansi kulit (SCL) dan *slope*-nya. Respons konduktansi kulit (SCR) dihitung sebagai puncak dengan *prominence* ≥ 0,05 µS. Suhu kulit direpresentasikan oleh rerata dan *slope*. Sinyal disegmentasi dengan *window* 5 detik. Karena *window* 5 detik hanya memuat sekitar 4–8 denyut, *window* 30 dan 60 detik juga diuji sebagai analisis sensitivitas fitur HRV.

### 2.7 Normalisasi *Baseline* Personal

Untuk setiap subjek *s* dan fitur *f*, nilai dinormalisasi terhadap statistik fase *baseline* subjek tersebut:

$$z\_{s,f}=\\frac{x\_{s,f}-\\mu^{\\text{baseline}}*{s,f}}{\\sigma^{\\text{baseline}}*{s,f}}$$

Normalisasi hanya memakai data subjek yang sama, sehingga tidak membocorkan informasi antar-subjek dan dapat diterapkan langsung di perangkat. Sebagai pembanding, digunakan normalisasi selisih (*x − µ*) dan tanpa normalisasi.

### 2.8 Klasifikasi dan Validasi

*Random Forest* (300 pohon, bobot kelas seimbang) dijalankan dalam *pipeline* imputasi median → standardisasi → klasifikasi, sehingga standardisasi hanya di-*fit* pada data latih. Sebagai pembanding, digunakan pengklasifikasi *fuzzy* berbasis aturan: derajat keanggotaan "mengarah ke lelah" dihitung dengan fungsi *ramp* pada setiap fitur ternormalisasi, kemudian dirata-ratakan dan dibandingkan dengan ambang. Validasi menggunakan *leave-one-subject-out* (LOSO). Metrik yang dilaporkan adalah akurasi, *precision*, *recall*, F1 (*macro*), dan *confusion matrix*, dengan target awal akurasi dan F1 ≥ 0,70.

### 2.9 Studi Awal pada Dataset Publik

Sebelum data primer tersedia, *pipeline* diuji pada dataset MEFAR \[5] (23 subjek, sesi pagi dan sore; sinyal BVP, EDA, HR, dan suhu kulit; label biner berbasis *Chalder Fatigue Scale*). Subjek 1–18 digunakan sebagai data latih dan subjek 19–23 sebagai data uji, dengan *window* 5 detik.

\---

## 3\. Hasil dan Pembahasan

### 3.1 Purwarupa

\[ISI: foto purwarupa akhir, casing tercetak, tampilan Nextion]. Purwarupa tahap awal (rangkaian *breadboard*) ditunjukkan pada **Gambar 3**.

> \*\*Gambar 3.\*\* Rangkaian percobaan sensor dengan ESP32. (`docs/img/purwarupa\_breadboard.jpg`)

### 3.2 Kalibrasi dan Akurasi Sensor

\[ISI dari `tests/hasil/laporan\_uji.md`]

**Tabel 3.** Hasil kalibrasi dan uji akurasi. \[ISI]

> \*\*Gambar 4.\*\* Grafik Bland–Altman HR dan suhu kulit; kurva linearitas GSR. \[ISI]

*Pertanyaan pemandu: apakah setiap parameter memenuhi kriteria? Pada kondisi apa error terbesar terjadi (mis. HR setelah aktivitas)?*

### 3.3 Keandalan Sistem

\[ISI: waktu respons, CV *repeatability*, operasi kontinu 1–2 jam]

### 3.4 Studi Awal pada Dataset MEFAR

**Tabel 4.** Hasil evaluasi awal pada data uji MEFAR (4.077 *window*: 2.038 kelas 0, 2.039 kelas 1)

|Model|Akurasi|Precision 0|Recall 0|F1 0|Precision 1|Recall 1|F1 1|
|-|-|-|-|-|-|-|-|
|Random Forest|53,05%|0,54|0,43|0,48|0,53|0,63|0,57|
|SVM|50,01%|0,00|0,00|0,00|0,50|1,00|0,67|
|XGBoost|48,86%|0,49|0,45|0,47|0,49|0,53|0,51|

!\[Confusion matrix Random Forest pada data uji MEFAR](figures/fig\_cm\_rf\_mefar.png)

**Gambar 5.** *Confusion matrix* *Random Forest* pada data uji MEFAR.

Ketiga model berada di sekitar tingkat tebakan acak. SVM memprediksi seluruh sampel sebagai kelas 1, sehingga akurasi 50,01% hanya mencerminkan distribusi kelas yang hampir seimbang. Hasil ini menunjukkan beberapa kelemahan *pipeline* awal: (1) hanya fitur EDA yang dinormalisasi, sementara fitur lain belum distandardisasi; (2) EDA dimasukkan sebagai nilai mentah per sampel, bukan sebagai fitur; (3) belum ada seleksi fitur; (4) variasi antarindividu belum ditangani; dan (5) *window* 5 detik terlalu pendek untuk estimasi HRV yang stabil. Perbaikan tersebut diterapkan pada *pipeline* akhir (Bagian 2.6–2.8). \[ISI: hasil MEFAR setelah perbaikan, bila dijalankan ulang]

### 3.5 Klasifikasi pada Data Primer

**Tabel 5.** Hasil validasi LOSO pada data primer (tempel dari `tests/hasil/klasifikasi\_ringkas.md`)

|Model|Normalisasi|Akurasi|Precision|Recall|F1|
|-|-|-|-|-|-|
|Random Forest|z-score *baseline*|\[ISI]|\[ISI]|\[ISI]|\[ISI]|
|Random Forest|tanpa|\[ISI]|\[ISI]|\[ISI]|\[ISI]|
|*Fuzzy*|z-score *baseline*|\[ISI]|\[ISI]|\[ISI]|\[ISI]|
|*Fuzzy*|tanpa|\[ISI]|\[ISI]|\[ISI]|\[ISI]|

*Pertanyaan pemandu: seberapa besar normalisasi baseline menaikkan F1 (kontribusi #2)? Fitur mana yang paling penting? Apakah RF lebih unggul daripada fuzzy, dan apakah perbedaannya sebanding dengan kemudahan menjalankan fuzzy di ESP32?*

### 3.6 Keterbatasan

\[ISI: sesuaikan] Jumlah responden terbatas; tugas kognitif dan pelabelan VAS bersifat laboratorium; perbandingan fase *baseline* dan *post* juga dapat dipengaruhi faktor waktu duduk dan postur, bukan semata kelelahan; klasifikasi di perangkat belum diimplementasikan; dan perangkat belum diuji pada lingkungan kerja nyata.

\---

## 4\. Kesimpulan

\[ISI setelah hasil tersedia] Penelitian ini mengembangkan perangkat skrining *mental fatigue* portabel berbasis PPG, GSR, dan suhu kulit dengan desain *hand-placement*. \[ISI: hasil kalibrasi utama]. Dengan normalisasi *baseline* personal, model \[ISI] mencapai akurasi \[ISI] dan F1 \[ISI] pada validasi LOSO. Penelitian lanjutan diarahkan pada \[ISI: klasifikasi di perangkat, jumlah responden lebih besar, uji lapangan].

## Ketersediaan Data dan Kode

Kode firmware, *pipeline* pengolahan data, desain perangkat keras, dan protokol pengujian tersedia di https://github.com/SyakilaNursyifa/mental-fatigue-screening. Data primer \[ISI: tersedia atas permintaan / terbuka sesuai persetujuan responden]. Dataset MEFAR tersedia dari penyedianya \[5].

## Ucapan Terima Kasih

\[ISI: Program Studi Teknik Biomedis ITERA, responden, pihak lain]

\---

## Daftar Pustaka

\[1] N. R. Adão Martins, S. Annaheim, C. M. Spengler, and R. M. Rossi, "Fatigue monitoring through wearables: A state-of-the-art review," *Frontiers in Physiology*, vol. 12, Art. no. 790292, 2021, doi: 10.3389/fphys.2021.790292.

\[2] A. Testa, A. Simeone, M. Zecca, A. Paoli, and L. Settineri, "Fuzzy-based sensor fusion for cognitive load assessment in inclusive manufacturing strategies," *Sensors*, vol. 25, no. 11, Art. no. 3356, 2025, doi: 10.3390/s25113356.

\[3] H. Yoshikawa, Y. Adachi, A. Baba, C. Takikawa, Y. Yamaguchi, W. Nakai, and D. Sudo, "Heart rate variability versus visual analog scale for objective and subjective mental fatigue detection: A randomized controlled trial," *PLOS Mental Health*, vol. 2, no. 1, Art. no. e0000240, 2025, doi: 10.1371/journal.pmen.0000240.

\[4] A. A. Al Fawwaz, O. N. Rahma, K. Ain, S. I. Ittaqillah, and R. Chai, "Measurement of mental workload using heart rate variability and electrodermal activity," *IEEE Access*, vol. 12, pp. 197589–197601, 2024, doi: 10.1109/ACCESS.2024.3521649.

\[5] S. Derdiyok, F. Patlar Akbulut, and C. Catal, "Neurophysiological and biosignal data for investigating occupational mental fatigue: MEFAR dataset," *Data in Brief*, vol. 52, Art. no. 109896, 2023, doi: 10.1016/j.dib.2023.109896.

\[6] C.-A. Cos, A. Lambert, A. Soni, H. Jeridi, C. Thieulin, and A. Jaouadi, "Enhancing mental fatigue detection through physiological signals and machine learning using contextual insights and efficient modelling," *Journal of Sensor and Actuator Networks*, vol. 12, no. 6, Art. no. 77, 2023, doi: 10.3390/jsan12060077.

\[7] H. C. Ates *et al.*, "End-to-end design of wearable sensors," *Nature Reviews Materials*, vol. 7, no. 11, pp. 887–907, 2022, doi: 10.1038/s41578-022-00460-x.

\[8]–\[…] \[ISI: rujukan tambahan — dampak *mental fatigue*, standar HRV, metode SCR, validasi sensor PPG/MLX90614]

