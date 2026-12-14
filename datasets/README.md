# Dataset Pertemuan 1-13

- **P1:** Iris bawaan `sklearn.datasets.load_iris`; tidak memerlukan CSV.
- **P2:** `WA_Fn-UseC_-Telco-Customer-Churn.csv`, disalin dari dataset pada proyek referensi `Tugas_Machine_Learning_Semester_6`.
- **P3:** data sintetis dari `make_classification`, seed 42; tidak memerlukan unduhan.
- **P4:** `titanic.csv`, sumber yang sama dengan dataset Seaborn: https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv
- **P5:** `breast-cancer-source/data.csv`, Wisconsin Diagnostic Breast Cancer dari Kaggle: https://www.kaggle.com/datasets/uciml/breast-cancer-wisconsin-data. Arsip unduhan asli disertakan sebagai `breast-cancer-source.zip`.
- **P6:** digit tulisan tangan 0-9 bawaan `sklearn.datasets.load_digits`; tidak memerlukan CSV.
- **P7:** Breast Cancer Wisconsin bawaan `sklearn.datasets.load_breast_cancer`; tidak memerlukan CSV tambahan.
- **P8:** Breast Cancer Wisconsin bawaan scikit-learn untuk latihan SVM.
- **P9:** Iris bawaan `sklearn.datasets.load_iris` untuk perbandingan ensemble.
- **P10:** data pelanggan sintetis dengan seed 42; bukan data Mall Customer asli.
- **P11:** Digits dan Iris bawaan scikit-learn untuk PCA, t-SNE, dan LDA.
- **P12:** Digits bawaan scikit-learn untuk MLP; tidak memerlukan unduhan dataset.
- **P13:** Flowers (`flower_photos`, 3.670 gambar/5 kelas) dari https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz dan CIFAR-10 (50.000 train/10.000 test) melalui `keras.datasets.cifar10.load_data()`. Bobot MobileNetV2 ImageNet dimuat lewat Keras. Cache dan hasil split gambar tidak ikut Git; notebook menyimpan outputnya.

CSV dipakai untuk menjalankan ulang notebook tanpa ketergantungan pada path `/content/` Google Colab. Notebook P5 membuang kolom `id` dan `Unnamed: 32` sebelum pemodelan, sesuai kode latihan.
