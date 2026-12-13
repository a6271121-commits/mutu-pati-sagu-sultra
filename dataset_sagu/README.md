# Dataset mutu pati sagu olahan tradisional

Data sintetis dengan acuan SNI 3729:2008, disusun untuk proyek UAS Kecerdasan Buatan:

> *Klasifikasi Mutu Pati Sagu Olahan Tradisional Sulawesi Tenggara Menggunakan AdaBoost dan MLP dengan Forward Chaining dan Certainty Factor*

| Identitas | |
|---|---|
| Nama | Muh. Zayyan |
| NIM | E1E125083 |
| Kelas | D |
| Jurusan | Teknik Informatika |
| Universitas | Universitas Halu Oleo |
| Jenis data | Sintetis (dibangkitkan sendiri) |
| Lisensi | CC BY 4.0 |

> **Catatan istilah.** SNI 3729:2008 memakai istilah *tepung sagu* untuk produk pati yang diekstrak dari batang pohon sagu (*Metroxylon* sp.). Karena itu, *tepung sagu* pada standar acuan merujuk pada objek yang dalam penelitian ini disebut *pati sagu*.

## Daftar isi

1. [Ringkasan dataset](#ringkasan-dataset)
2. [Struktur berkas](#struktur-berkas)
3. [Alasan memakai data sintetis](#alasan-memakai-data-sintetis)
4. [Pembuatan data](#pembuatan-data)
5. [Definisi label](#definisi-label)
6. [Pengolahan data](#pengolahan-data)
7. [Keterbatasan](#keterbatasan)
8. [Reproduksi](#reproduksi)
9. [Rujukan](#rujukan)

## Ringkasan dataset

| Aspek | Keterangan |
|---|---|
| Jumlah sampel | 1.500 |
| Kelas mutu | Lulus, Perbaikan, Ditolak |
| Pembagian data | 1.200 latih dan 300 uji (80/20, berstrata) |
| Seed | 42 |

| Parameter | Batas | Dipakai oleh |
|---|---|---|
| `kadar_air` | maksimal 13% | Model ML |
| `kadar_abu` | maksimal 0,5% | Model ML |
| `kadar_pati` | minimal 65% | Model ML |
| `serat_kasar` | maksimal 0,5% | Model ML |
| `kehalusan` | minimal 95% | Model ML |
| `derajat_asam` | maksimal 4,0 | Mesin aturan |
| `benda_asing` | tidak boleh ada | Mesin aturan |
| `serangga` | tidak boleh ada | Mesin aturan |

## Struktur berkas

### Data mentah (`data_mentah/`)

| Berkas | Isi |
|---|---|
| `data_sagu_mentah.csv` | 1.500 sampel sebelum pengolahan |
| `batas_SNI_3729_2008.csv` | Batas Tabel 1 SNI dan parameter yang dipakai |
| `acuan_literatur.csv` | Rentang nilai parameter mutu pati/tepung sagu dari literatur pembanding |
| `kamus_data.csv` | Penjelasan tiap kolom |

### Data olahan (`data_olahan/`)

| Berkas | Isi |
|---|---|
| `data_sagu_bersih.csv` | Data setelah validasi, ditambah kode label |
| `data_latih.csv`, `data_uji.csv` | Pembagian 80/20 berstrata (1.200 latih, 300 uji) |
| `data_*_terstandar.csv` | Fitur model yang distandarkan (z-score) |
| `parameter_standardisasi.json` | Mean dan simpangan baku dari data latih |
| `ringkasan_per_kelas.csv` | Rata-rata dan simpangan baku per kelas |
| `laporan_pengolahan.json` | Hasil pemeriksaan kualitas data |

### Skrip (`skrip/`)

Berisi skrip pembuat data dan pengolahnya (seed 42).

## Alasan memakai data sintetis

Saya tidak menemukan dataset publik mutu pati/tepung sagu yang berlabel, dan waktu proyek tidak cukup untuk uji laboratorium lengkap. Data dibangkitkan dengan batas dari SNI 3729:2008 Tabel 1 dan galat pengukuran berikut.

| Parameter | Galat pengukuran | Dasar |
|---|---|---|
| Kadar air | 2% | RSD maksimal di standar (butir A.6.6) |
| Kadar abu | 3% | RSD maksimal di standar (butir A.7.6) |
| Kadar pati | 2% | Ditetapkan di skrip |
| Serat kasar | 3% | Ditetapkan di skrip |
| Kehalusan | 1% | Ditetapkan di skrip |
| Derajat asam | 3% | Ditetapkan di skrip |

## Pembuatan data

1. Tiap sampel diberi "kualitas pengolahan" acak (laten) yang membuat parameter saling berkorelasi.
2. Nilai sebenarnya tiap parameter dibangkitkan dari sebaran normal yang bergantung pada kualitas tersebut. Benda asing dan serangga dibangkitkan secara acak dengan peluang yang juga bergantung pada kualitas.
3. Label dihitung dari nilai sebenarnya, tetapi yang disimpan adalah nilai diamati, yaitu nilai sebenarnya ditambah galat pengukuran. Karena itu, sampel di dekat batas SNI bisa tampak berbeda dari labelnya, seperti pada pengukuran nyata.

## Definisi label

Standar hanya mengenal lulus atau tidak lulus uji (SNI butir 8). Pembagian tiga kelas berikut adalah definisi operasional proyek, bukan bagian dari SNI.

| Kode | Label | Kriteria |
|:---:|---|---|
| 0 | Lulus | Semua parameter memenuhi Tabel 1, tanpa benda asing atau serangga |
| 1 | Perbaikan | Ada parameter yang melanggar, tiap penyimpangan paling besar 20% dari batasnya, tanpa benda asing atau serangga |
| 2 | Ditolak | Ada benda asing atau serangga, atau ada penyimpangan lebih dari 20% dari batas |

## Pengolahan data

1. Validasi nilai kosong, duplikat, dan rentang fisik. Tidak ada data yang dibuang (lihat `laporan_pengolahan.json`).
2. Pengodean label menjadi 0, 1, dan 2.
3. Pembagian data latih dan uji secara berstrata (seed 42).
4. Standardisasi z-score yang dihitung hanya dari data latih.

Model ML hanya melihat lima fitur: `kadar_air`, `kadar_abu`, `kadar_pati`, `serat_kasar`, dan `kehalusan`. Fitur `derajat_asam`, `benda_asing`, dan `serangga` hanya dipakai mesin aturan.

## Keterbatasan

- Data sintetis tidak menggambarkan kondisi lapangan secara langsung. Akurasi model pada data ini tidak boleh diklaim sebagai performa pengujian laboratorium di lapangan.
- Sebaran data tidak dikalibrasi penuh terhadap publikasi. Rata-rata kadar pati sintetis sekitar 69,5%, lebih rendah dari nilai sekitar 88% yang dilaporkan sebagian publikasi. Serat kasar sintetis (0,11 sampai 0,81%) juga lebih rendah dari angka BPTP Sultra (1,35 sampai 2,20%). Lihat `data_mentah/acuan_literatur.csv`.
- Parameter yang membutuhkan uji laboratorium khusus (residu SO2, logam berat, dan cemaran mikroba) tidak dimodelkan.
- Pembagian kelas *Perbaikan* dan *Ditolak* merupakan definisi operasional peneliti.
- Dataset tidak memuat data pribadi, identitas perajin/pengolah, maupun lokasi spesifik individu, sesuai Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi.

## Reproduksi

```bash
pip install pandas numpy scikit-learn
python skrip/01_buat_data_mentah.py
python skrip/02_olah_data.py
```

## Rujukan

Badan Standardisasi Nasional. (2008). *SNI 3729:2008 Tepung sagu* (revisi SNI 01-3729-1995). BSN.

Nilai pembanding dari literatur lain tercantum pada berkas `data_mentah/acuan_literatur.csv`.
