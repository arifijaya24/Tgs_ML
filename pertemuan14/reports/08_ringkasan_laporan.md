# Prediksi Harga Laptop Menggunakan Decision Tree, Random Forest, dan Support Vector Regression

Nama: Ari Fijaya  
NPM: 202343500352  
Kelas: X7C  
Machine Learning Semester 6 | P14

## Abstrak

Penelitian ini membandingkan Decision Tree Regressor, Random Forest Regressor, dan Support Vector Regression untuk memprediksi harga laptop dalam euro. Model terpilih Random Forest (tuned) mendapat MAE CV 182.03 +/- 18.82 EUR. Holdout menghasilkan MAE 188.35 EUR, RMSE 287.34 EUR, dan R-squared 0.8233.

## 1. Pendahuluan

Harga laptop diperkirakan dari spesifikasi perangkat. Target Price_euros bersifat numerik kontinu, sehingga penelitian memakai regresi. MAE menjadi metrik pemilihan karena menyatakan rata-rata besar kesalahan dalam satuan harga. Penelitian ini memakai data historis Kaggle dan bukan daftar harga laptop Indonesia saat ini.

## 2. Dataset

Laptop Price dari Kaggle (muhammetvarl) memiliki 1303 baris dan 13 kolom. Terdapat 0 missing value; 29 duplikat spesifikasi dan harga dibuang sehingga tersisa 1274 baris. Target berkisar 174.00-6099.00 EUR. Sepuluh spesifikasi digunakan; laptop_ID dan Product dikeluarkan. CSV asli dan arsip sumber dipertahankan. Sumber: https://www.kaggle.com/datasets/muhammetvarl/laptop-price

## 3. Preprocessing dan Split

GroupShuffleSplit seed 42 memisahkan profil spesifikasi hasil parsing menjadi 1020 train dan 254 test. Profil identik selalu di partisi sama, walaupun harga berbeda. CV memakai GroupKFold 5-fold training dengan kelompok yang sama. Harga tidak menjadi fitur maupun dasar pembentukan kelompok. Imputasi median/kategori, one-hot encoding dan scaling dipelajari di dalam fold. Outlier harga dipertahankan karena laptop premium mungkin valid.

## 4. Rekayasa Fitur dan Model

RAM dan berat diubah ke numerik. CPU dipisah menjadi model dan GHz. Layar menjadi resolusi X/Y, PPI, Touchscreen, dan IPS. Penyimpanan dijumlah per jenis SSD, HDD, Flash, Hybrid; 1TB=1000GB. Sepuluh input menjadi 14 fitur numerik dan 5 kategori sebelum encoding. StandardScaler fitur numerik dipakai pada SVR. Semua model dibungkus TransformedTargetRegressor dengan StandardScaler target, fit dalam fold, dan prediksi dikembalikan ke EUR.

## 5. Eksperimen dan Pemilihan

Decision Tree, Random Forest, dan SVR dinilai pada fold yang sama. GridSearchCV menguji 6, 8, dan 6 kandidat masing-masing; set parameter memasukkan konfigurasi baseline. Kandidat baseline serta tuning dibandingkan berdasarkan MAE CV terkecil, diikuti RMSE untuk seri. DummyRegressor median menjadi pembanding. Holdout baru digunakan setelah pemilihan, tanpa pemilihan ulang. Pencarian parameter dapat membuat skor CV optimistis.

## 6. Hasil dan Pembahasan

Model terpilih Random Forest (tuned). Parameter: {"regressor__model__max_depth": null, "regressor__model__max_features": 0.8, "regressor__model__min_samples_leaf": 1, "regressor__model__n_estimators": 100}. MAE holdout 188.35 EUR, RMSE 287.34 EUR, R-squared 0.8233. Dummy median mendapat MAE 518.98 EUR. MAE adalah rata-rata besar kesalahan, bukan batas galat setiap prediksi. RMSE lebih sensitif terhadap kesalahan besar. R-squared bukan persentase akurasi. Grafik residual dan permutation importance digunakan untuk interpretasi, bukan pemilihan ulang.

## 7. Deployment

Aplikasi Streamlit menerima merek, tipe, layar, CPU, RAM, penyimpanan, GPU, sistem operasi, dan berat. Pipeline menggunakan satuan EUR asli. Tampilan prediksi, MAE, dan CSV dikonversi ke rupiah menggunakan kurs tetap 1 EUR = Rp 19.928,78, titik tengah jual/beli Bank Indonesia tanggal 8 Desember 2026. Acuan tersimpan di currency_config.json dan tercantum di aplikasi/unduhan. Harga rupiah dibulatkan ke satu rupiah. Ini konversi dataset historis, bukan harga pasar Indonesia terkini. Sumber kurs: https://www.bi.go.id/en/statistik/informasi-kurs/transaksi-bi/transaksi-bi/Default.aspx

## 8. Kesimpulan dan Batasan

Random Forest dipilih dari kandidat yang diuji berdasarkan MAE CV training. Hasil hanya mewakili pembagian data ini; perlu validasi eksternal pada perangkat serta harga terbaru. Fitur CPU/GPU kategori baru ditangani encoder tetapi prediksinya belum tervalidasi. Ablation rekayasa fitur dan uji kestabilan beberapa split belum dilakukan. Importance tidak membuktikan sebab akibat atau menyatakan harga jual yang pasti.

## Daftar Pustaka

muhammetvarl. Laptop Price [Dataset]. Kaggle. https://www.kaggle.com/datasets/muhammetvarl/laptop-price. Diakses 8 Desember 2026.
Dokumentasi scikit-learn: https://scikit-learn.org/stable/