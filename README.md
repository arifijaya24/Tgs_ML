# Praktikum Machine Learning

**Nama: Ari Fijaya**  
**NPM: 202343500352**  
**Kelas: X7C**

## Pertemuan 1-13

Notebook menyimpan hasil eksekusi berupa tabel, teks, dan grafik di dalam file `.ipynb`, sehingga hasilnya dapat dilihat ketika file notebook dibuka di GitHub setelah di-commit dan di-push.

| Pertemuan | Materi | Notebook |
|---|---|---|
| P1 | Klasifikasi Iris dengan KNN | [Buka notebook](pertemuan1/latihan1MachineLearning.ipynb) |
| P2 | Learning curve dan kompleksitas Decision Tree | [Buka notebook](pertemuan2/latihan2MachineLearning.ipynb) |
| P3 | Preprocessing dan kelas tidak seimbang | [Buka notebook](pertemuan3/latihan3MachineLearning.ipynb) |
| P4 | Perbandingan fitur pada dataset Titanic | [Buka notebook](pertemuan4/latihan4MachineLearning.ipynb) |
| P5 | Cross-validation dan pemilihan Decision Tree | [Buka notebook](pertemuan5/latihan5MachineLearning.ipynb) |
| P6 | KNN vs Gaussian Naive Bayes pada digit tulisan tangan | [Buka notebook](pertemuan6/Latihan6MachineLearning.ipynb) |
| P7 | Confusion matrix, ROC, PR curve, dan evaluasi klasifikasi | [Buka notebook](pertemuan7/Latihan7MachineLearning.ipynb) |
| P8 | Support Vector Machine, tuning kernel, dan decision boundary | [Buka notebook](pertemuan8/Bab08_SVM.ipynb) |
| P9 | Decision Tree, Random Forest, AdaBoost, dan Gradient Boosting pada Iris | [Buka notebook](pertemuan9/Bab09_Ensemble.ipynb) |
| P10 | K-Means, Hierarchical, dan DBSCAN pada pelanggan sintetis | [Buka notebook](pertemuan10/Bab10_Clustering.ipynb) |
| P11 | PCA, t-SNE, dan LDA pada Digits serta Iris | [Buka notebook](pertemuan11/Bab11_DimReduction.ipynb) |
| P12 | MLP Keras/TensorFlow, arsitektur jaringan, dan early stopping | [Buka notebook](pertemuan12/Bab12_MLP.ipynb) |
| P13 | CNN pada CIFAR-10 dan transfer learning MobileNetV2 pada bunga | [Buka notebook](pertemuan13/Bab13_CNN_TransferLearning.ipynb) |

Sertakan folder `datasets/` agar notebook dapat dijalankan ulang. P1 menggunakan Iris bawaan scikit-learn dan P3 menggunakan data sintetis. P2, P4, dan P5 memakai CSV lokal yang disertakan. Tautan badge Colab pada notebook merupakan tautan notebook acuan; hasil pengerjaan Ari ada pada file lokal di tabel ini.

Untuk menjalankan ulang seluruh notebook dari folder proyek:

```bat
python -m pip install -r requirements.txt
python tools\jalankan_p1_p5.py
```

Hasil pemeriksaan eksekusi tersimpan di `tools/hasil_eksekusi_p1_p5.json`. Jangan menghapus output notebook sebelum commit jika ingin hasilnya ikut tampil di GitHub.

Untuk menjalankan ulang P6-P7 saja:

```bat
python tools\jalankan_notebook.py --start 6 --end 7
```

P6 memakai dataset digit tulisan tangan dan P7 memakai Breast Cancer Wisconsin bawaan scikit-learn. Keduanya tidak memerlukan CSV tambahan. Hasil eksekusi P6-P7 tersimpan di `tools/hasil_eksekusi_p6_p7.json`.

Untuk menjalankan ulang P8-P11:

```bat
python tools\jalankan_notebook.py --start 8 --end 11
```

P12 menggunakan TensorFlow/Keras dan dijalankan pada Python 3.13. Untuk lingkungan baru, instal `requirements-mlp.txt` di lingkungan Python 3.13 terpisah, kemudian jalankan notebook. Pada Google Colab dapat menggunakan runtime yang menyediakan TensorFlow. Hasil tersimpan tetap dapat dibaca di GitHub tanpa memasang TensorFlow.

P8-P12 memuat identitas lengkap dan ringkasan yang dihitung dari hasil eksekusi aktual. P9 dan latihan kedua P11 menggunakan Iris. P10 memakai data sintetis bergaya pelanggan, bukan dataset Mall Customer asli. Hasil eksekusi tercatat di `tools/hasil_eksekusi_p8_p11.json` dan `tools/hasil_eksekusi_p12_p12.json`.

P13 menggunakan lingkungan TensorFlow yang sama dengan P12. Seluruh data Flowers dan CIFAR-10 serta 15 epoch pada masing-masing eksperimen dipertahankan. Backbone MobileNetV2 dibekukan dan fiturnya dihitung sekali per citra; waktu transfer learning mencakup ekstraksi tersebut serta training head. Jalur inferensi model gambar diperiksa terhadap jalur fitur cache. Pengukuran waktu kedua pendekatan mencerminkan biaya pipeline yang berbeda, bukan biaya operasi yang identik.

P13 dapat dijalankan pada CPU, tetapi membutuhkan waktu lebih lama daripada P12. Dataset/bobot diunduh oleh Keras jika belum tersedia. Folder `pertemuan13/dataset/` dan cache `.runtime/` tidak ikut Git; tabel dan grafik tetap tertanam di notebook. Hasil eksekusi P13 dicatat di `tools/hasil_eksekusi_p13_p13.json`.

Proyek harga laptop beserta makalah dan PPT berada di [pertemuan14](pertemuan14/README.md).
