# Asal Dataset Laptop Price

- Penyedia: **muhammetvarl**, Kaggle.
- Halaman: https://www.kaggle.com/datasets/muhammetvarl/laptop-price
- Endpoint: https://www.kaggle.com/api/v1/datasets/download/muhammetvarl/laptop-price
- Diunduh: **8 Desember 2026** untuk P14 Ari Fijaya.
- Arsip asli: `laptop-price.zip`.
- CSV hasil ekstraksi: `laptop-price-source/laptop_price.csv`, encoding latin-1.
- Data asli: **1.303 baris, 13 kolom**.
- Target: **Price_euros**, harga dalam euro (EUR).

CSV asli dipertahankan. Kolom laptop_ID dan Product tidak menjadi input model. Sepuluh kolom spesifikasi diparsing menjadi fitur numerik dan kategori di dalam Pipeline. SHA-256 CSV dihitung pada eksekusi dan tercatat di `reports/01_data_summary.json` serta `reports/08_evaluasi_final.json`.

Duplikat spesifikasi+harga dihapus untuk analisis. Profil hasil parsing identik selalu dikelompokkan saat split/CV, walaupun harga berbeda. Folder `processed/` menyimpan split mentah, bukan data yang sudah di-fit encoder/scaler. Dataset historis ini tidak menyatakan harga pasar Indonesia terbaru.
