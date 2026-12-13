# PERNYATAAN PENGGUNAAN KECERDASAN BUATAN (AI)

**Identitas Mahasiswa:**
* **Nama:** Muh. Zayyan
* **NIM:** E1E125083
* **Kelas:** D
* **Mata Kuliah:** Kecerdasan Buatan (EEA63032)
* **Judul Proyek:** *Klasifikasi Mutu Pati Sagu Olahan Tradisional Sulawesi Tenggara Menggunakan AdaBoost dan MLP dengan Forward Chaining dan Certainty Factor*

---

Sesuai dengan ketentuan integritas akademik pada *Panduan Proyek Final (UAS) Kecerdasan Buatan*, saya menyatakan bahwa seluruh rancangan arsitektur sistem, pemilihan parameter SNI 3729:2008, perumusan basis pengetahuan aturan *Forward Chaining* & *Certainty Factor*, serta verifikasi eksperimen merupakan karya dan tanggung jawab saya sendiri. Dalam proses pengerjaan proyek ini, saya memanfaatkan perangkat kecerdasan buatan sebagai alat bantu pendukung dengan rincian sebagai berikut:

| No. | Alat AI yang Digunakan | Bagian Proyek yang Dibantu | Cara Pemeriksaan dan Verifikasi Hasil |
| :---: | :--- | :--- | :--- |
| 1 | **Gemini (Google AI)** | Penyusunan skrip pembangkitan data sintetis terkalibrasi SNI 3729:2008 (`SEED = 42`), implementasi validasi silang *5-Fold Stratified CV*, serta perumusan sintaks modul inferensi *Forward Chaining* dan *Certainty Factor* (`Mutu_Tepung_Sagu.ipynb`). | Menjalankan ulang seluruh sel kode secara berurutan pada lingkungan Python/Colab dan mencocokkan setiap angka metrik (*Accuracy*, *Precision*, *Recall*, *F1-Score*, *Confusion Matrix*) dengan tabel dan grafik pada *draft paper* serta poster. |
| 2 | **Gemini (Google AI)** | Pembuatan tata letak kode antarmuka prototipe web interaktif berbasis HTML/CSS/JavaScript (`index.html`) dan skrip visualisasi grafik resolusi tinggi 300 DPI. | Menguji langsung seluruh skenario masukan (*Lulus*, *Perbaikan*, *Ditolak*, dan kasus batas) pada antarmuka web dan membandingkan keluarannya terhadap fungsi `inferensi_hibrida()` di notebook Python agar konsisten 100%. |
| 3 | **Gemini (Google AI)** | Penyuntingan struktur kalimat akademik berbahasa Indonesia, penyusunan kerangka naskah sesuai templat jurnal **JUTEKINF**, dan ringkasan poin tata letak poster ilmiah A1. | Memeriksa silang seluruh angka, ambang batas baku mutu terhadap dokumen resmi **SNI 3729:2008** (*Tepung sagu*), memverifikasi fisik seluruh $\ge 20$ referensi berformat APA Style, dan memeriksa tingkat kemiripan (*similarity*) naskah agar berada di bawah batas maksimal $15\%$. |

---

Kendari, 13 Desember 2026  

**Muh. Zayyan**  
NIM: E1E125083
