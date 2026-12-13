# Klasifikasi Mutu Pati Sagu Olahan Tradisional Sulawesi Tenggara Menggunakan AdaBoost, MLP, dan Forward Chaining–Certainty Factor

Repositori ini berisi kode sumber, dataset sintetis terkalibrasi **SNI 3729:2008**, serta dokumentasi eksperimen untuk proyek akhir mata kuliah **Kecerdasan Buatan (EEA63032)**, Program Studi Teknik Informatika, Universitas Halu Oleo.

| Identitas | Keterangan |
| :--- | :--- |
| **Nama Mahasiswa** | Muh. Zayyan |
| **NIM / Kelas** | E1E125083 / Kelas D |
| **Dosen Pengampu** | Rizal Adi Saputra, S.T., M.Kom. |
| **Target Publikasi** | JUTEKINF (Jurnal Teknologi Komputer dan Informasi) |
| **Lisensi Data & Kode** | CC BY 4.0 / MIT |

---

## 1. Ringkasan Sistem Hibrida

Sistem menggabungkan **pembelajaran mesin (Machine Learning)** dan **sistem pakar berbasis aturan (AI Klasik)** untuk mengklasifikasikan mutu pati sagu olahan tradisional ke dalam 3 kelas operasional: **Lulus (Kode 0)**, **Perbaikan (Kode 1)**, dan **Ditolak (Kode 2)**.

1. **Modul Machine Learning (5 Parameter Fisikokimia):**
   * Mengevaluasi `kadar_air` (maks. 13%), `kadar_abu` (maks. 0,5%), `kadar_pati` (min. 65%), `serat_kasar` (maks. 0,5%), dan `kehalusan` lolos ayakan 100 mesh (min. 95%).
   * Membandingkan dua algoritma: **AdaBoost** (`DecisionTreeClassifier(max_depth=2)`, `n_estimators=150`, `learning_rate=0.5`) dan **Multi-Layer Perceptron / MLP** (`hidden_layer_sizes=(64, 32)`, aktivasi `ReLU`, solver `Adam`, `early_stopping=True`).
2. **Modul Inferensi Klasik — Forward Chaining & Certainty Factor (8 Aturan `R1`–`R8`):**
   * Menggabungkan probabilitas posterior rata-rata ML dengan 3 parameter keamanan pangan yang tidak dilihat ML (`derajat_asam` maks. 4,0 mL NaOH 1N/100g, `benda_asing`, dan `serangga`) serta rasio penyimpangan terhadap ambang SNI 3729:2008.
   * Menghasilkan keputusan akhir, nilai keyakinan (*Certainty Factor*), jejak aturan aktif (`R1`–`R8`), serta rekomendasi tindakan perbaikan bagi pengolah.

---

## 2. Basis Pengetahuan Aturan (`R1`–`R8`)

| Kode | Kondisi (*Antecedent*) | Keputusan | CF Pakar | Rekomendasi Tindakan |
| :---: | :--- | :---: | :---: | :--- |
| **R1** | `benda_asing == 1` | Ditolak | `1,00` | Tolak sampel; bersihkan ulang dan saring cemaran fisik |
| **R2** | `serangga == 1` | Ditolak | `1,00` | Tolak sampel; sanitasi ruang penyimpanan & pengemasan |
| **R3** | `derajat_asam > 4,80` (deviasi > 20%) | Ditolak | `0,95` | Tolak sampel; fermentasi berlebih, jangan simpan lama |
| **R4** | `4,00 < derajat_asam <= 4,80` (tanpa cemaran fisik) | Perbaikan | `0,85` | Perbaiki pencucian & percepat pengeringan pati basah |
| **R5** | Deviasi parameter ML > 20% dari ambang SNI | Ditolak | `0,90` (terbobot ML) | Tolak sampel; mutu jauh di luar baku mutu SNI 3729:2008 |
| **R6** | Deviasi parameter ML <= 20% (tanpa cemaran fisik) | Perbaikan | `0,80` (terbobot ML) | Keringkan ulang (jika air > 13%) atau ayak ulang (< 95%) |
| **R7** | Seluruh 8 parameter memenuhi SNI 3729:2008 | Lulus | `0,95` (terbobot ML) | Pati sagu layak edar dan memenuhi baku mutu SNI |
| **R8** | Nilai ukur di batas SNI namun prediksi ML = *Perbaikan* | Perbaikan | `0,75` (terbobot ML) | Lakukan pemeriksaan ulang laboratorium di area batas galat RSD |

---

## 3. Ringkasan Hasil Pengujian (`n = 300` Data Uji)

Dataset terdiri atas **1.500 sampel sintetis** (`SEED = 42`) dengan pembagian berstrata **80% data latih (1.200 sampel)** dan **20% data uji (300 sampel)**. Dokumentasi lengkap dataset tersedia di [`dataset_sagu/README.md`](dataset_sagu/README.md).

| Model / Arsitektur | Accuracy | Macro Precision | Macro Recall | Macro F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| **AdaBoost** (5 Fitur) | 73,33% | 70,45% | 70,92% | 70,51% |
| **MLP 64-32** (5 Fitur) | 82,00% | 82,19% | 78,27% | 79,16% |
| **Sistem Hibrida (ML + FC-CF)** | **95,33%** | **95,94%** | **95,33%** | **95,59%** |

* **Validasi Silang 5-Fold Stratified CV (`n = 1.200`):** Macro F1-Score AdaBoost mencapai `68,59% (±3,40%)` dan MLP mencapai `75,74% (±3,64%)`.
* **Deteksi Kelas Ditolak (`n = 68`):** AdaBoost mengenali `36/68` (`52,9%`) dan MLP `37/68` (`54,4%`), sedangkan **Sistem Hibrida** mengenali **`65/68` (`95,6%`)** sampel berisiko secara akurat.

---

## 4. Cara Menjalankan Kode

1. **Kloning repositori & pasang dependensi:**
   ```bash
   git clone https://github.com/<USERNAME_GITHUB>/mutu-pati-sagu-sultra.git
   cd mutu-pati-sagu-sultra
   pip install -r requirements.txt
   ```
2. **Jalankan eksperimen & simulasi sampel baru:**
   * Buka `Mutu_Tepung_Sagu.ipynb` menggunakan Jupyter Notebook atau Google Colab.
   * Jalankan seluruh sel secara berurutan dari bagian **0 (Persiapan)** hingga **9 (Demo Interaktif Pengujian Sampel Baru)** menggunakan fungsi `uji_sampel_baru(...)`.

---

## 5. Etika, Keterbatasan, & Kontribusi SDGs

* **Keterbatasan Data:** Dataset merupakan data sintetis terkalibrasi parameter literatur & SNI 3729:2008 sehingga belum menggantikan pengujian laboratorium lapangan secara langsung, serta tidak mengandung data pribadi individu (sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi).
* **Mitigasi Risiko:** Sistem menampilkan peringatan dan meminta verifikasi manual apabila tingkat keyakinan (*Certainty Factor*) rendah atau berada di area ambang batas galat pengukuran.
* **Kontribusi SDGs:** Mendukung **SDG 2** (*Tanpa Kelaparan*), **SDG 8** (*Pekerjaan Layak dan Pertumbuhan Ekonomi*), dan **SDG 12** (*Konsumsi dan Produksi yang Bertanggung Jawab*).
* **Transparansi AI:** Rincian alat kecerdasan buatan yang digunakan beserta metode verifikasinya terdokumentasi pada [`PERNYATAAN_PENGGUNAAN_AI.md`](PERNYATAAN_PENGGUNAAN_AI.md).
