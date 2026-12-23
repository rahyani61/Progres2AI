# Pemeriksa Klaim Hoaks

IndoBERT + Gemini + Tavily. Tugas Besar mata kuliah Kecerdasan Buatan.

Sistem ini membantu memeriksa apakah sebuah berita atau postingan terindikasi hoaks. Sistem tidak langsung memvonis "hoaks" atau "fakta". Sistem menampilkan bukti dan link dari media tepercaya, supaya pengguna bisa membaca dan menilai sendiri.

## Anggota kelompok

- Rahyani
- Muh Arif Zulfikar
- Nurfaidah Febriani
- Muh Iqbal

## Status progres

| Progres | Fokus | Status |
|---|---|---|
| 1 | Merancang arsitektur | Selesai |
| 2 | Menyiapkan data dan membuktikan alur jalan | Sedang dikerjakan (versi ini) |
| 3 | Membuat model utama (IndoBERT) | Belum |
| 4 | Pengujian, analisis, dan laporan akhir | Belum |

Setiap progres diberi penanda (tag) di GitHub, misalnya `progres-2`, supaya versi tiap tahap bisa dibuka kembali.

## Cara kerja singkat

1. Pengguna menempel teks berita atau postingan.
2. Gemini mengambil inti klaim dari teks itu.
3. Tavily (mesin pencari) mencari klaim itu di media tepercaya (Kompas, Tempo, Antara, TurnBackHoax) dan memberi link aslinya.
4. Gemini membaca artikel yang ditemukan, lalu menilai: mendukung, membantah, atau tidak berkaitan.
5. Hasil ditampilkan di web, lengkap dengan link sumber.

Model IndoBERT (dilatih sendiri) akan menambahkan skor gaya penulisan di progres 3.

## Isi folder

```
projek_hoaks/
├── README.md             halaman depan proyek
├── requirements.txt      daftar library yang harus dipasang
├── .gitignore            daftar file yang tidak ikut diunggah
├── .env.example          contoh isi file .env (tanpa key asli)
├── cek.py                pemeriksa klaim (Gemini + Tavily)
├── app.py                tampilan web (Streamlit)
├── lihat_data.py         melihat isi dataset
├── latih_baseline.py     membuat model pertama yang sederhana
├── hasil/                hasil model (dibuat otomatis oleh latih_baseline.py)
└── docs/
    └── Arsitektur_Sistem_Deteksi_Hoaks.pdf    dokumen progres 1
```

Tidak ikut diunggah ke GitHub (hanya ada di laptop):

- `.env`: berisi API key pribadi.
- `venv/`: folder library, bisa dibuat ulang dari `requirements.txt`.
- `data/`: dataset milik orang lain, unduh sendiri dari link di bagian Dataset.
- `__pycache__/`: file sampah otomatis dari Python.

## Cara menjalankan

1. Siapkan lingkungan Python (Windows):

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Siapkan API key. Salin `.env.example` menjadi `.env`, lalu isi key sendiri:

   ```
   GEMINI_API_KEY=isi_key_gemini_di_sini
   TAVILY_API_KEY=isi_key_tavily_di_sini
   ```

   Key Gemini dibuat di aistudio.google.com, key Tavily di tavily.com.

3. Jalankan web:

   ```
   streamlit run app.py
   ```

   Buka `localhost:8501` di browser jika tidak terbuka otomatis.

4. Jalankan model pertama (baseline). Unduh dulu datasetnya (lihat bagian Dataset), letakkan di folder `data/`, lalu:

   ```
   python latih_baseline.py
   ```

   Hasilnya muncul di layar dan tersimpan di folder `hasil/`.

## Dataset

Deteksi Berita Hoaks Indo (Kaggle, Mochamad Abdul Azis):
https://www.kaggle.com/datasets/mochamadabdulazis/deteksi-berita-hoaks-indo-dataset

- Sumber: Antaranews, Kompas, Detik (berita valid) dan TurnBackHoax.id (hoaks).
- Jumlah: 12.141 berita valid dan 11.816 hoaks.
- Lisensi: untuk riset dan pendidikan. Hak cipta artikel milik masing-masing situs.
- Letak file: `data/Cleaned Dataset V3/` berisi empat file `*_cleaned_v3.csv`. Program hanya memakai empat file ini.

Temuan saat mengenali data:

- Panjang teks berbeda jauh: berita valid rata-rata sekitar 106 kata, hoaks sekitar 61 kata. Kalau dibiarkan, model bisa menebak hanya dari panjangnya. Karena itu panjang teks valid disamakan dengan hoaks.
- Ada kata yang membocorkan jawaban. Kata "narasi" muncul di sekitar 26,6% teks hoaks, tapi hanya sekitar 0,6% teks valid. Kata seperti ini dibuang.
- Teks yang sama persis (duplikat) dibuang.
- Pembagian data: 80% latih, 10% validasi, 10% uji.

## Hasil progres 2

Model pertama (baseline) memakai TF-IDF dan Regresi Logistik. Model ini hanya menghitung kata dan tidak memahami arti kalimat. Fungsinya sebagai patokan: kalau IndoBERT nanti tidak jauh lebih baik dari ini, berarti model yang rumit belum terlalu berguna.

Data uji: 2.392 teks (1.214 valid, 1.178 hoaks).

| Percobaan | Akurasi | F1 valid | F1 hoaks |
|---|---|---|---|
| Teks apa adanya (tahun masih ada) | 96,49% | 0,9657 | 0,9640 |
| Tahun dihapus dari teks | 96,07% | 0,9617 | 0,9597 |

Catatan: menghapus tahun hanya menurunkan akurasi sekitar 0,4 poin, jadi tahun bukan jalan pintas utama. Kata yang paling dipakai model menunjukkan ia sebagian mengenali gaya penulisan (misalnya `video`, `akun`, `facebook`, `beredar` untuk hoaks; `mengatakan`, `menteri` untuk berita resmi) dan topik yang sedang ramai (`jokowi`, `prabowo`, `israel`). Jadi angka ini belum tentu berlaku untuk klaim dari sumber lain.

## Keterbatasan

- Model hanya mengenali gaya tulisan dan topik, bukan fakta. Model tidak tahu berita terbaru.
- Hasil pencarian Tavily bisa kurang relevan, dan penilaian Gemini bisa keliru. Karena itu link selalu ditampilkan agar pengguna bisa membaca sumbernya.
- Hasil sistem adalah indikasi dan bukti pembanding, bukan vonis mutlak.
- Pemakaian API gratis dibatasi kuota dan butuh internet.

## Rencana berikutnya

- Progres 3: melatih IndoBERT, membandingkannya dengan baseline, dan menampilkan skornya di web.
- Progres 4: pengujian klaim yang lebih banyak, analisis kesalahan, dan laporan akhir. Input gambar dan chat tanya-jawab sebagai tambahan.

## Catatan keamanan

Jangan pernah mengunggah file `.env`. Kalau tidak sengaja terunggah, menghapusnya belakangan tidak cukup karena masih tersimpan di riwayat git. Buat ulang kedua API key.