# P14 - Prediksi Harga Laptop

**Nama: Ari Fijaya**  
**NPM: 202343500352**  
**Kelas: X7C**  
Machine Learning Semester 6

Dataset: [Laptop Price - muhammetvarl, Kaggle](https://www.kaggle.com/datasets/muhammetvarl/laptop-price). CSV asli berisi **1.303 laptop dan 13 kolom**. Target **Price_euros** berupa harga numerik dalam **EUR**, sehingga tugas ini memakai **regresi**, bukan klasifikasi.

Model menerima 10 spesifikasi: merek, tipe, ukuran layar, resolusi, prosesor, RAM, penyimpanan, GPU, sistem operasi, dan berat. ID serta nama produk tidak menjadi prediktor. **Aplikasi menampilkan harga, MAE, dan CSV hasil prediksi dalam rupiah.** Harga sumber bersifat historis dan bukan harga laptop Indonesia saat ini.

Kurs acuan tetap **1 EUR = Rp 19.928,78**, hasil titik tengah kurs jual Rp 20.029,34 dan beli Rp 19.828,21 dari [Bank Indonesia, 8 Desember 2026](https://www.bi.go.id/en/statistik/informasi-kurs/transaksi-bi/transaksi-bi/Default.aspx), dibulatkan dua desimal. Acuan tersimpan di `currency_config.json`; tidak diperbarui otomatis. Training dan evaluasi ilmiah tetap memakai satuan EUR asli; `currency.py` mengonversi hasil ke IDR. CSV unduhan memuat `predicted_price_idr`, kurs, dan tanggal acuan. Harga rupiah dibulatkan ke rupiah penuh.

## Menjalankan di CMD

```bat
cd /d C:\Github\AriFijaya\P14
Buka_Aplikasi.bat
```

Buka **Local URL** yang tampil di terminal. Jika port 8501 sedang dipakai, Streamlit dapat memilih port berikutnya. Terminal harus tetap terbuka; tekan Ctrl+C untuk berhenti.

Untuk lingkungan baru, gunakan Python 3.14 dan instal dependensi terlebih dahulu:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Buka_Aplikasi.bat
```

Model sudah disertakan setelah eksperimen, sehingga aplikasi dapat digunakan tanpa training ulang. Untuk mengulang training dan seluruh laporan:

```bat
python run_all.py
```

## Sembilan Tahap

1. Data understanding: sumber, skema, missing value, duplikat, distribusi harga.
2. EDA: korelasi numerik, RAM/SSD vs harga, harga per merek pada train.
3. Preprocessing: deduplikasi spesifikasi+harga, split kelompok profil, imputasi/encoding/scaling dalam CV.
4. Feature engineering: RAM GB, berat kg, CPU GHz/model, resolusi/PPI, layar sentuh/IPS, penyimpanan per jenis.
5. Training tiga algoritma: Decision Tree Regressor, Random Forest Regressor, SVR. DummyRegressor median sebagai referensi.
6. Hyperparameter tuning: GridSearchCV grouped 5-fold pada training.
7. Evaluasi: perbandingan MAE, RMSE, R-squared baseline dan tuning.
8. Pemilihan: MAE CV train terkecil dari baseline serta tuning; evaluasi holdout, model, PDF.
9. Deployment: Streamlit, input manual dan batch CSV dengan hasil rupiah dan informasi kurs.

Setiap tahap memiliki script dan notebook. Jalankan notebook 01-08 berurutan dengan `p14_common.py` serta folder `datasets/` di lokasi yang sama. Notebook 09 memuat perintah membuka aplikasi. Di Colab, unggah seluruh folder P14, ekstrak, lalu pindah direktori ke P14.

## Metode

Duplikat 10 spesifikasi+harga dibuang sebelum split. GroupShuffleSplit seed 42 memisahkan ~80:20 kelompok profil hasil parsing, sehingga profil identik tidak melintasi train/test. GroupKFold 5-fold training juga mempertahankan kelompok itu. ID, Product, dan Price_euros tidak digunakan sebagai input.

Pipeline memuat parsing deterministik, imputasi median/most_frequent, OneHotEncoder, StandardScaler numerik untuk SVR, serta estimator. TransformedTargetRegressor dengan StandardScaler menstandarkan target dalam setiap fold dan mengembalikan hasil ke EUR. Parameter preprocessing tidak dipelajari pada holdout. Konfigurasi baseline masuk ruang pencarian tuning.

MAE lebih rendah lebih baik dan dipakai untuk pemilihan; RMSE mengutamakan kesalahan besar, R-squared bukan persentase akurasi. Harga ekstrem valid tetap digunakan. Skor CV tuning dapat optimistis; holdout hanya untuk evaluasi akhir setelah pemilihan. MAE bukan interval keyakinan setiap prediksi. Dataset tidak mewakili semua laptop atau harga terkini, dan importance tidak membuktikan kausalitas.

## Hasil dan Berkas

Makalah lengkap dan presentasi final tersedia di `laporan/`:

- `Makalah_Harga_Laptop_Ari_Fijaya.docx` dan `.pdf`: makalah ringkas dengan struktur BAB I-V, bahasa sederhana, identitas lengkap, hasil aktual, grafik rupiah, dan daftar pustaka.
- `Presentasi_Harga_Laptop_Ari_Fijaya.pptx` dan `.pdf`: rangkuman makalah dalam 12 slide, dengan kalimat yang dapat dibaca langsung saat presentasi. Sebaran harga, perbandingan model, serta harga aktual vs prediksi memakai tiga gambar yang sama dengan makalah.

Folder `laporan/` hanya berisi empat berkas final tersebut. Kode pembuat dokumen berada di `tools/dokumen/`. Ringkasan eksperimen otomatis ditempatkan di `reports/` agar tidak memenuhi folder laporan.

Eksekusi memakai **1.020 baris train** dan **254 baris holdout**, setelah 29 duplikat spesifikasi+harga dihapus. Model terpilih **Random Forest hasil tuning**. Rerata MAE CV **EUR 182,03 +/- 18,82**; MAE holdout **EUR 188,35**, RMSE **EUR 287,34**, R-squared **0,8233**. Dummy median mendapat MAE holdout **EUR 518,98**. MAE bukan jaminan galat maksimal atau interval keyakinan setiap prediksi.

Sembilan notebook sudah dieksekusi dan menyimpan output tanpa error cell. Model tersimpan menghasilkan ulang metrik; parsing penyimpanan, validasi input buruk, inferensi CSV, pemuatan ulang modul proyek lama, serta prediksi manual Streamlit sudah diperiksa. PDF makalah juga diverifikasi dapat dibaca.

Metrik aktual, checksum, serta versi paket dicatat di `reports/08_evaluasi_final.json`. Grafik ada di `figures/`, tabel dan prediksi di `reports/`, Pipeline di `models/model_terbaik.joblib`, makalah final di `laporan/Makalah_Harga_Laptop_Ari_Fijaya.pdf`. Gunakan model joblib tepercaya dengan versi paket sesuai requirements.txt.
