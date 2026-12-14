"""Makalah ringkas dan PPT yang bisa dibaca langsung; input dari hasil eksperimen."""
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
OUT = BASE / "laporan"
ASSETS = HERE / "assets"
sys.path.append(str(BASE / ".document-tools"))
from docx import Document
from docx.shared import Cm, Inches as DI, Pt as DP, RGBColor as DC
from docx.enum.text import WD_ALIGN_PARAGRAPH as WA, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

M = json.loads((BASE / "reports/08_evaluasi_final.json").read_text())
FX = json.loads((BASE / "currency_config.json").read_text())
RATE = FX["idr_per_eur"]
NAME, NPM, KELAS = "Ari Fijaya", "202343500352", "X7C"
NAVY, TEAL, GRAY, BG, WHITE = "142D45", "087F8C", "536477", "F4F7FA", "FFFFFF"
TITLE = "Prediksi Harga Laptop dengan Machine Learning"


def rows(name):
    with (BASE / "reports" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


T = rows("06_tuned_cv.csv")
EXAMPLE = rows("08_test_predictions.csv")[0]


def num(value, decimals=2):
    return f"{float(value):,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def rp(value):
    return "Rp " + num(float(value) * RATE, 0)


def paper():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin = Cm(3.3), Cm(2.7)
    s.top_margin, s.bottom_margin = Cm(2.5), Cm(2.5)
    s.header_distance, s.footer_distance = Cm(1.1), Cm(1.1)
    s.different_first_page_header_footer = True
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Times New Roman", DP(12)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = DP(7)
    for name in ["Heading 1", "Heading 2"]:
        h = doc.styles[name]
        h.font.name, h.font.size = "Times New Roman", DP(14 if name == "Heading 1" else 12)
        h.font.color.rgb = DC.from_string(NAVY)
        h.paragraph_format.keep_with_next = True
    s.header.paragraphs[0].text = "P14  |  PREDIKSI HARGA LAPTOP"
    s.header.paragraphs[0].runs[0].font.size = DP(9)
    footer = s.footer.paragraphs[0]
    footer.alignment = WA.CENTER
    run = footer.add_run()
    start, instr, end = OxmlElement("w:fldChar"), OxmlElement("w:instrText"), OxmlElement("w:fldChar")
    start.set(qn("w:fldCharType"), "begin")
    instr.text = "PAGE"
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([start, instr, end])
    doc.core_properties.title, doc.core_properties.author = TITLE, NAME
    doc.core_properties.subject = f"NPM {NPM} | Kelas {KELAS}"

    def p(text):
        para = doc.add_paragraph(text)
        para.alignment = WA.JUSTIFY
        return para

    def h(text):
        doc.add_heading(text, 2)

    def chapter(text):
        doc.add_page_break()
        para = doc.add_heading(text, 1)
        para.alignment = WA.CENTER

    def table(headers, data, caption):
        cap = doc.add_paragraph(caption)
        cap.alignment = WA.CENTER
        cap.paragraph_format.keep_with_next = True
        cap.runs[0].font.size = DP(10)
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        repeat = OxmlElement("w:tblHeader")
        t.rows[0]._tr.get_or_add_trPr().append(repeat)
        for cell, label in zip(t.rows[0].cells, headers):
            cell.text = label
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), NAVY)
            cell._tc.get_or_add_tcPr().append(shade)
            for run in cell.paragraphs[0].runs:
                run.font.bold = True
                run.font.color.rgb = DC(255, 255, 255)
        for values in data:
            for cell, label in zip(t.add_row().cells, values):
                cell.text = str(label)
        for row in t.rows:
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.line_spacing = 1.1
                    para.paragraph_format.space_after = DP(4)
                    for run in para.runs:
                        run.font.size = DP(10)
        doc.add_paragraph().paragraph_format.space_after = DP(0)

    def fig(file, caption, width=5.6):
        para = doc.add_paragraph()
        para.alignment = WA.CENTER
        para.paragraph_format.keep_with_next = True
        para.add_run().add_picture(str(ASSETS / file), width=DI(width))
        para = doc.add_paragraph(caption)
        para.alignment = WA.CENTER
        para.paragraph_format.line_spacing = 1
        para.runs[0].font.size = DP(10)

    for label, size in [("MAKALAH", 20), (TITLE.upper(), 18), ("Perbandingan Decision Tree, Random Forest, dan SVR", 13), ("Tugas P14 - Machine Learning Semester 6", 12)]:
        para = doc.add_paragraph()
        para.alignment = WA.CENTER
        para.paragraph_format.space_after = DP(22)
        r = para.add_run(label)
        r.font.size, r.bold = DP(size), size >= 18
    doc.add_paragraph("\n\n")
    for label in ["Disusun oleh:", NAME, f"NPM: {NPM}", f"Kelas: {KELAS}"]:
        para = doc.add_paragraph(label)
        para.alignment = WA.CENTER
    doc.add_paragraph("\n\n")
    doc.add_paragraph("2026").alignment = WA.CENTER

    chapter("ABSTRAK")
    p(f"Penelitian ini bertujuan memperkirakan harga laptop dari spesifikasi perangkat dan membandingkan tiga model, yaitu Decision Tree, Random Forest, dan Support Vector Regression (SVR). Dataset berasal dari Kaggle dan berisi 1.303 baris. Setelah 29 duplikat dihapus, tersisa 1.274 baris yang dibagi menjadi 1.020 data latih dan 254 data uji. Model dipilih berdasarkan rata-rata kesalahan harga pada validasi silang data latih. Random Forest menghasilkan nilai terbaik dengan MAE validasi EUR 182,03. Pada data uji, MAE model sebesar EUR 188,35 atau sekitar {rp(M['mae_test'])}, dengan R² 0,8233. Model kemudian diterapkan pada aplikasi Streamlit yang menerima input spesifikasi dan menampilkan estimasi harga dalam rupiah. Harga rupiah menggunakan kurs acuan tetap, sehingga hasilnya merupakan konversi data historis dan bukan harga jual pasti di pasar Indonesia.")
    p("Kata kunci: harga laptop, regresi, Random Forest, prediksi harga, Streamlit.")

    chapter("DAFTAR ISI")
    titles = ["ABSTRAK", "DAFTAR ISI", "BAB I PENDAHULUAN", "BAB II DASAR TEORI", "BAB III METODE PENELITIAN", "BAB IV HASIL DAN PEMBAHASAN", "BAB V KESIMPULAN DAN SARAN", "DAFTAR PUSTAKA"]
    toc = json.loads((HERE / "halaman.json").read_text()) if (HERE / "halaman.json").exists() else {}
    for label in titles:
        para = doc.add_paragraph()
        para.paragraph_format.tab_stops.add_tab_stop(Cm(14.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        para.add_run(label + "\t" + str(toc.get(label, "")))

    chapter("BAB I PENDAHULUAN")
    h("1.1 Latar Belakang")
    p("Harga laptop berkaitan dengan banyak spesifikasi, seperti prosesor, RAM, penyimpanan, layar, dan merek. Karena tiap laptop memiliki kombinasi yang berbeda, memperkirakan harga hanya dari satu komponen sering kali tidak cukup. Machine learning dapat digunakan untuk mempelajari hubungan antara beberapa spesifikasi dan harga secara bersamaan.")
    p("Pada penelitian ini, sistem mempelajari data laptop dari Kaggle [1]. Keluaran yang dihasilkan berupa angka harga, sehingga masalahnya termasuk regresi. Tiga model dibandingkan untuk mengetahui model yang memberikan kesalahan prediksi paling kecil. Model terpilih kemudian digunakan dalam aplikasi sederhana.")
    h("1.2 Rumusan Masalah")
    p("Masalah yang dibahas adalah bagaimana mengolah spesifikasi laptop menjadi data yang dapat dipakai model, model mana yang memberikan hasil terbaik, dan bagaimana menampilkan hasil prediksi melalui aplikasi yang mudah digunakan.")
    h("1.3 Tujuan")
    p("Penelitian bertujuan membuat alur pengolahan data yang konsisten, membandingkan Decision Tree, Random Forest, dan SVR, mengukur kesalahan pada data uji, serta menyediakan prediksi harga rupiah melalui aplikasi Streamlit.")
    h("1.4 Batasan")
    p("Data berasal dari satu dataset historis. Model memakai sepuluh spesifikasi, sedangkan ID, nama produk, dan harga tidak dipakai sebagai input. Hasil rupiah merupakan konversi harga euro pada dataset, bukan hasil pengumpulan harga toko di Indonesia. Sistem digunakan sebagai demonstrasi akademik.")

    chapter("BAB II DASAR TEORI")
    h("2.1 Regresi dan Tiga Model yang Dibandingkan")
    p("Regresi mempelajari hubungan antara data masukan dan keluaran berupa angka. Dalam proyek ini, masukannya adalah spesifikasi laptop dan keluarannya adalah harga. Ketika spesifikasi baru dimasukkan, model menghasilkan perkiraan berdasarkan pola yang dipelajari.")
    table(["Model", "Penjelasan sederhana"], [("Decision Tree", "Membuat aturan bertahap untuk membagi laptop ke kelompok yang lebih serupa, lalu memperkirakan harganya."), ("Random Forest", "Menggabungkan banyak pohon keputusan agar hasil tidak bergantung pada satu pohon saja."), ("SVR", "Mencari pola hubungan spesifikasi dan harga dengan mengatur toleransi kesalahan serta penalti model.")], "Tabel 2.1 Model regresi yang digunakan [2]")
    h("2.2 Data Latih, Validasi, dan Data Uji")
    p("Data latih digunakan untuk membangun model. Validasi silang membagi data latih menjadi beberapa bagian untuk membandingkan hasil secara bergantian. Data uji disimpan terpisah dan baru dinilai setelah model dipilih. Dengan cara ini, pemilihan model tidak dilakukan menggunakan hasil data uji [3].")
    h("2.3 Cara Membaca Hasil")
    table(["Ukuran", "Arti"], [("MAE", "Rata-rata besar selisih harga prediksi dan aktual. Semakin kecil, semakin baik."), ("RMSE", "Ukuran kesalahan yang lebih peka terhadap selisih harga yang besar."), ("R²", "Ukuran kecocokan model terhadap variasi harga data uji. Bukan persentase prediksi tepat.")], "Tabel 2.2 Ukuran evaluasi [4]")
    p("Penelitian menggunakan MAE sebagai dasar utama pemilihan model karena nilainya mudah dibaca dalam satuan harga. MAE merupakan rata-rata, sehingga tidak berarti setiap prediksi memiliki kesalahan yang sama atau selalu berada di bawah angka tersebut.")

    chapter("BAB III METODE PENELITIAN")
    h("3.1 Dataset dan Input")
    p("Dataset Laptop Price dari Kaggle memiliki 1.303 baris dan 13 kolom [1]. Pemeriksaan awal tidak menemukan nilai kosong. Kolom harga bernama Price_euros dan menggunakan satuan euro. Sepuluh spesifikasi dipakai sebagai input, seperti ditunjukkan pada Tabel 3.1.")
    table(["Kelompok", "Spesifikasi"], [("Identitas perangkat", "Merek dan tipe laptop"), ("Layar", "Ukuran layar dan resolusi"), ("Komponen utama", "Prosesor, RAM, penyimpanan, dan GPU"), ("Pendukung", "Sistem operasi dan berat")], "Tabel 3.1 Sepuluh input prediksi")
    h("3.2 Pembersihan dan Pembagian Data")
    p("Sebanyak 29 baris dengan spesifikasi dan harga yang sama dihapus, sehingga tersisa 1.274 baris. Data dibagi menjadi 1.020 baris untuk pelatihan dan 254 baris untuk pengujian. Laptop dengan profil spesifikasi hasil pengolahan yang identik selalu ditempatkan pada kelompok yang sama. Tujuannya agar profil yang sama tidak muncul sekaligus pada data latih dan data uji.")
    h("3.3 Pengolahan Spesifikasi")
    p("Spesifikasi berbentuk teks diubah menjadi informasi yang dapat dipakai model. Contohnya, RAM 8GB menjadi angka 8, berat 1.8kg menjadi 1,8, dan penyimpanan dipisah berdasarkan jenis serta kapasitasnya. Resolusi layar digunakan untuk menghitung kepadatan piksel. Merek dan kategori lain diubah menjadi representasi angka menggunakan one-hot encoding.")
    table(["Contoh masukan", "Hasil pengolahan"], [("8GB", "RAM = 8 GB"), ("256GB SSD + 1TB HDD", "SSD = 256 GB; HDD = 1.000 GB"), ("Intel Core i5 7200U 2.5GHz", "Model CPU dan frekuensi 2,5 GHz"), ("1920x1080, layar 15,6 inci", "Resolusi dan kepadatan piksel layar")], "Tabel 3.2 Contoh pengolahan fitur")
    h("3.4 Pelatihan dan Pemilihan Model")
    p("Decision Tree, Random Forest, dan SVR dibandingkan pada lima bagian validasi silang yang sama. Pengelompokan profil juga dipertahankan pada proses validasi. Pengaturan model dicari melalui GridSearchCV, dengan 6 kandidat Decision Tree, 8 kandidat Random Forest, dan 6 kandidat SVR. Model dipilih berdasarkan MAE validasi terkecil, bukan berdasarkan hasil data uji.")
    p("Pengisian nilai kosong, pengubahan kategori, dan penyesuaian skala dihitung hanya dari bagian data latih pada setiap validasi. Semua langkah disimpan bersama model dalam sebuah pipeline. Dengan demikian, aplikasi menggunakan pengolahan yang sama dengan proses pelatihan.")
    h("3.5 Konversi ke Rupiah")
    p(f"Pelatihan dan perhitungan awal memakai satuan euro asli. Aplikasi mengonversi hasil dengan rumus harga rupiah = harga euro × {num(RATE)}. Kurs tetap tersebut berasal dari titik tengah kurs jual dan beli Bank Indonesia tanggal 8 Desember 2026 [5]. Nilai akhir dibulatkan ke rupiah penuh. Konversi ini tidak mengubah data menjadi harga ritel Indonesia terbaru.")

    chapter("BAB IV HASIL DAN PEMBAHASAN")
    h("4.1 Ringkasan Data")
    table(["Pemeriksaan", "Hasil"], [("Data awal", "1.303 baris"), ("Duplikat yang dihapus", "29 baris"), ("Data untuk analisis", "1.274 baris"), ("Data latih", "1.020 baris"), ("Data uji", "254 baris")], "Tabel 4.1 Ringkasan data")
    fig("distribusi_rupiah.png", "Gambar 4.1 Sebaran harga sumber setelah dikonversi ke rupiah")
    p("Harga laptop tersebar pada rentang yang cukup lebar. Laptop dengan harga tinggi tetap digunakan karena dapat mewakili perangkat premium. Karena itu, model perlu dinilai menggunakan besar kesalahan, bukan hanya melihat apakah harga prediksi tampak mengikuti pola umum.")
    h("4.2 Perbandingan Model")
    data = []
    for row in T:
        data.append([row["model"], num(row["mae_cv_mean"]), rp(row["mae_cv_mean"])])
    table(["Model setelah tuning", "MAE validasi (EUR)", "Setara rupiah"], data, "Tabel 4.2 Perbandingan rata-rata kesalahan pada validasi silang")
    fig("perbandingan_cv_rupiah.png", "Gambar 4.2 Perbandingan kesalahan model sebelum dan sesudah tuning")
    p("Random Forest memperoleh MAE validasi paling kecil, yaitu EUR 182,03. SVR memperoleh EUR 193,49, sedangkan Decision Tree memperoleh EUR 241,66. Oleh karena itu, Random Forest dipilih sebagai model akhir. Model ini menggunakan 100 pohon. Perbaikan dari pengaturan awalnya relatif kecil, sehingga tuning tidak dianggap memberikan peningkatan yang besar.")
    h("4.3 Hasil pada Data Uji")
    table(["Ukuran", "Hasil"], [("MAE", f"EUR 188,35 / {rp(M['mae_test'])}"), ("RMSE", f"EUR 287,34 / {rp(M['rmse_test'])}"), ("R²", "0,8233"), ("MAE prediksi sederhana dengan median", f"EUR 518,98 / {rp(M['dummy_mae_test'])}")], "Tabel 4.3 Hasil pengujian pada 254 laptop")
    p(f"MAE sebesar {rp(M['mae_test'])} berarti rata-rata besar selisih harga prediksi dan harga aktual pada data uji adalah sekitar Rp3,75 juta. Angka ini bukan jaminan bahwa setiap prediksi akan memiliki kesalahan di bawah Rp3,75 juta. Sebagai pembanding, prediksi sederhana yang selalu menggunakan median harga data latih menghasilkan kesalahan rata-rata yang lebih besar.")
    p("Nilai R² sebesar 0,8233 menunjukkan model cukup mampu mengikuti variasi harga pada data uji proyek ini. Nilai tersebut tidak sama dengan akurasi 82,33%. Model dan pengaturannya sudah dipilih sebelum data uji dinilai.")
    fig("aktual_prediksi_rupiah.png", "Gambar 4.3 Perbandingan harga aktual dan harga prediksi", 5.15)
    h("4.4 Spesifikasi yang Banyak Digunakan Model")
    p("Pengujian dengan mengacak nilai satu fitur menunjukkan bahwa RAM memberi pengaruh prediktif paling besar terhadap hasil model, diikuti CPU dan beberapa spesifikasi lain. Artinya, model banyak memanfaatkan informasi tersebut. Hasil ini tidak membuktikan bahwa menaikkan RAM selalu menyebabkan kenaikan harga dengan jumlah tertentu.")
    h("4.5 Aplikasi dan Contoh Prediksi")
    p("Aplikasi Streamlit menyediakan input manual dan unggahan CSV. Pengguna memasukkan spesifikasi, lalu menekan tombol prediksi. Hasil ditampilkan dalam rupiah. File hasil unduhan juga menyimpan kurs dan tanggal acuannya agar nilai konversi dapat diperiksa.")
    table(["Bagian", "Contoh dari hasil data uji"], [("Laptop", f"{EXAMPLE['Company']} {EXAMPLE['TypeName']}"), ("CPU / RAM", f"{EXAMPLE['Cpu']} / {EXAMPLE['Ram']}"), ("Penyimpanan", EXAMPLE["Memory"]), ("Harga aktual setara rupiah", rp(EXAMPLE["actual_price_eur"])), ("Harga prediksi setara rupiah", rp(EXAMPLE["predicted_price_eur"]))], "Tabel 4.4 Contoh prediksi dari data uji")

    chapter("BAB V KESIMPULAN DAN SARAN")
    h("5.1 Kesimpulan")
    p("Spesifikasi laptop berhasil diolah menjadi masukan model melalui pipeline yang sama pada pelatihan dan aplikasi. Dari tiga algoritma yang dibandingkan, Random Forest memperoleh rata-rata kesalahan validasi terkecil dan dipilih sebagai model akhir.")
    p(f"Pada 254 data uji, model menghasilkan MAE EUR 188,35 atau {rp(M['mae_test'])}, RMSE EUR 287,34, dan R² 0,8233. Aplikasi dapat menerima spesifikasi secara manual maupun melalui CSV, kemudian menampilkan perkiraan harga dalam rupiah.")
    h("5.2 Saran")
    p("Dataset berasal dari satu sumber historis. Faktor seperti pajak, promosi, kondisi barang, dan garansi belum dimodelkan. Karena itu, hasil belum dapat dianggap sebagai harga jual pasti di pasar Indonesia.")
    p("Pengembangan berikutnya sebaiknya menggunakan data laptop yang lebih baru, termasuk harga ritel Indonesia. Model perlu diuji pada data luar serta beberapa pembagian data untuk menilai kestabilannya. Kurs konversi juga perlu diperbarui secara terdokumentasi apabila aplikasi tetap menggunakan sumber harga euro.")

    chapter("DAFTAR PUSTAKA")
    refs = [
        "[1] muhammetvarl. Laptop Price [Dataset]. Kaggle. https://www.kaggle.com/datasets/muhammetvarl/laptop-price",
        "[2] scikit-learn Developers. Decision Trees, Random Forest, dan Support Vector Regression. https://scikit-learn.org/stable/supervised_learning.html",
        "[3] scikit-learn Developers. Cross-validation dan Group K-Fold. https://scikit-learn.org/stable/modules/cross_validation.html",
        "[4] scikit-learn Developers. Regression metrics. https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics",
        "[5] Bank Indonesia. Kurs Transaksi BI, 8 Desember 2026. " + FX["source"],
    ]
    for label in refs:
        p(label).alignment = WA.LEFT
    p("Sumber data dan dokumentasi diakses pada 8 Desember 2026. Angka eksperimen dibaca dari berkas hasil proyek, terutama 06_tuned_cv.csv, 08_evaluasi_final.json, dan 08_test_predictions.csv.")
    doc.save(OUT / "Makalah_Harga_Laptop_Ari_Fijaya.docx")


def slides():
    prs = Presentation()
    prs.slide_width, prs.slide_height = I(13.333), I(7.5)
    prs.core_properties.title, prs.core_properties.author = "Rangkuman Makalah Prediksi Harga Laptop", NAME
    prs.core_properties.subject = f"{NPM} | {KELAS}"

    def box(s, x, y, w, h, fill):
        shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, I(x), I(y), I(w), I(h))
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(fill)
        shape.line.fill.background()
        return shape

    def text(s, x, y, w, h, content, size=25, color=NAVY, bold=False):
        shape = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = I(.01)
        tf.margin_top = tf.margin_bottom = I(.01)
        for i, line in enumerate(content.split("\n")):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.text = line
            para.font.name, para.font.size = "Aptos", Pt(size)
            para.font.bold = bold
            para.font.color.rgb = RGBColor.from_string(color)
            para.space_after = Pt(16)
        return shape

    def slide(title, chapter, dark=False):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = RGBColor.from_string(NAVY if dark else BG)
        color = WHITE if dark else NAVY
        box(s, .7, .6, .08, .5, TEAL)
        text(s, 1, .57, 11.45, .9, title, 32, color, True)
        text(s, 1, 1.46, 11.4, .35, chapter, 13, "8CBEC8" if dark else TEAL, True)
        box(s, .75, 7.05, 11.8, .012, "43566A" if dark else "D8E1EA")
        text(s, .8, 7.17, 11.2, .2, f"{NAME}  |  NPM {NPM}  |  {KELAS}", 10, "C0D0DE" if dark else GRAY)
        text(s, 12.05, 7.13, .5, .3, str(len(prs.slides)), 12, "C0D0DE" if dark else GRAY)
        return s

    def sentences(s, items, y=2.25, x=1, width=11.25, size=26, step=1.2, dark=False):
        for i, line in enumerate(items):
            text(s, x, y+i*step, width, step-.15, line, size, WHITE if dark else NAVY)

    def image(s, file, x, y, w, h):
        with Image.open(ASSETS / file) as im:
            factor = min(w/im.width, h/im.height)
            dw, dh = im.width*factor, im.height*factor
        s.shapes.add_picture(str(ASSETS / file), I(x+(w-dw)/2), I(y+(h-dh)/2), width=I(dw), height=I(dh))

    s = slide("Prediksi Harga Laptop", "RANGKUMAN MAKALAH P14", True)
    text(s, 1, 2.25, 10.8, 1.3, "Perbandingan Decision Tree,\nRandom Forest, dan SVR", 35, WHITE, True)
    text(s, 1, 4.55, 10.9, 1.5, f"{NAME}\nNPM: {NPM}  |  Kelas: {KELAS}", 27, WHITE)

    s = slide("Latar Belakang", "BAB I · PENDAHULUAN")
    sentences(s, ["Harga laptop berkaitan dengan banyak spesifikasi, seperti prosesor, RAM, penyimpanan, dan layar.", "Karena kombinasinya berbeda-beda, memperkirakan harga hanya dari satu komponen belum cukup.", "Penelitian ini menggunakan machine learning untuk mempelajari hubungan spesifikasi dan harga."])

    s = slide("Tujuan Penelitian", "BAB I · PENDAHULUAN")
    sentences(s, ["Tujuan penelitian ini adalah membuat sistem yang memperkirakan harga dari spesifikasi laptop.", "Tiga model dibandingkan untuk memilih model dengan rata-rata kesalahan paling kecil.", "Model terpilih kemudian diterapkan pada aplikasi yang menampilkan harga dalam rupiah."])

    s = slide("Data yang Digunakan", "BAB III · DATASET")
    image(s, "distribusi_rupiah.png", .85, 2.05, 7.4, 4.35)
    text(s, 8.55, 2.3, 3.8, 3.95, "Dataset sumber memuat 1.303 laptop.\nSetelah 29 duplikat dihapus, tersisa 1.274 baris.\nHarga tersebar pada beberapa rentang, termasuk laptop premium.", 23)
    text(s, 1, 6.5, 11.3, .35, "Gambar 4.1 dari makalah: sebaran harga sumber dalam juta rupiah.", 15, TEAL)

    s = slide("Pengolahan dan Pembagian Data", "BAB III · METODE")
    sentences(s, ["Spesifikasi teks diubah menjadi angka, misalnya RAM 8GB menjadi 8 dan berat 1.8kg menjadi 1,8.", "Data dibagi menjadi 1.020 baris untuk pelatihan dan 254 baris untuk pengujian.", "Profil spesifikasi yang sama selalu dikelompokkan agar tidak masuk sekaligus ke data latih dan data uji."])

    s = slide("Tiga Model yang Dibandingkan", "BAB II–III · DASAR TEORI DAN METODE")
    sentences(s, ["Decision Tree memperkirakan harga melalui aturan yang membagi data menjadi kelompok lebih serupa.", "Random Forest menggabungkan banyak pohon keputusan agar hasil tidak bergantung pada satu pohon.", "SVR mencari pola hubungan spesifikasi dan harga dengan mengatur toleransi kesalahan model."], size=25)

    s = slide("Hasil Perbandingan Model", "BAB IV · VALIDASI PADA DATA LATIH")
    image(s, "perbandingan_cv_rupiah.png", .85, 1.95, 7.8, 4.55)
    text(s, 8.95, 2.35, 3.45, 3.7, "Random Forest memiliki rata-rata kesalahan validasi paling kecil.\nKarena itu, model ini dipilih sebagai model akhir dengan 100 pohon.", 23)
    text(s, 1, 6.5, 11.3, .35, "Gambar 4.2 dari makalah: MAE lebih rendah berarti kesalahan harga lebih kecil.", 15, TEAL)

    s = slide("Hasil Pengujian Model", "BAB IV · HASIL PADA 254 DATA UJI")
    box(s, 1, 2.1, 5.45, 1.2, WHITE)
    text(s, 1.2, 2.25, 5.05, .3, "RATA-RATA KESALAHAN (MAE)", 15, GRAY)
    text(s, 1.2, 2.68, 5.05, .55, rp(M["mae_test"]), 31, TEAL, True)
    text(s, 1, 3.65, 5.35, 2.65, "Rata-rata selisihnya sekitar Rp3,75 juta.\nTitik dekat garis berarti prediksi mendekati harga aktual.\nR² = 0,8233, bukan persentase akurasi.", 21)
    image(s, "aktual_prediksi_rupiah.png", 6.75, 1.95, 5.75, 4.6)
    text(s, 1, 6.5, 11.3, .35, "Gambar 4.3 dari makalah. MAE bukan jaminan batas kesalahan setiap prediksi.", 15, TEAL)

    s = slide("Spesifikasi yang Banyak Digunakan Model", "BAB IV · PEMBAHASAN")
    sentences(s, ["Pengujian menunjukkan bahwa informasi RAM banyak digunakan model dalam memperkirakan harga.", "CPU, berat, resolusi layar, dan penyimpanan juga membantu membedakan harga antarlaptop.", "Temuan ini menunjukkan pola prediksi, bukan bukti bahwa satu komponen selalu menaikkan harga dengan jumlah tertentu."], size=25)

    s = slide("Cara Kerja Aplikasi", "BAB IV · PENERAPAN DAN CONTOH")
    sentences(s, ["Pengguna memilih spesifikasi laptop, lalu menekan tombol prediksi. Aplikasi juga dapat membaca beberapa laptop dari CSV.", f"Pada salah satu contoh data uji, harga prediksinya {rp(EXAMPLE['predicted_price_eur'])}, sedangkan harga aktual setara {rp(EXAMPLE['actual_price_eur'])}.", f"Hasil rupiah memakai kurs tetap 1 euro = Rp {num(RATE)}, dengan acuan Bank Indonesia tanggal 8 Desember 2026."], size=24, step=1.32)

    s = slide("Keterbatasan Penelitian", "BAB IV–V · BATASAN DAN SARAN")
    sentences(s, ["Data yang digunakan bersifat historis, sehingga belum mewakili semua laptop dan harga terbaru.", "Konversi rupiah bukan harga toko Indonesia karena pajak, promosi, garansi, dan kondisi barang tidak dimodelkan.", "Pengembangan berikutnya perlu memakai data terbaru serta pengujian tambahan pada data di luar dataset ini."], size=25)

    s = slide("Kesimpulan", "BAB V · PENUTUP", True)
    sentences(s, ["Dari tiga model yang dibandingkan, Random Forest memberikan rata-rata kesalahan validasi paling kecil.", "Model dapat diterapkan pada aplikasi untuk menghasilkan perkiraan harga rupiah dari spesifikasi laptop.", "Hasil ini merupakan estimasi akademik yang masih perlu diuji pada harga pasar terbaru."], size=27, dark=True)
    text(s, 1, 6.25, 11.4, .4, "Terima kasih. Pertanyaan dan masukan dipersilakan.", 20, "9BD9DD", True)
    for index, s in enumerate(prs.slides):
        spoken = []
        for shape in s.shapes:
            if shape.has_text_frame:
                spoken.append(shape.text_frame.text)
        s.notes_slide.notes_text_frame.text = "Isi slide dapat dibaca langsung.\n\n" + "\n\n".join(spoken) + "\n\nSumber: makalah pendamping dan hasil proyek P14. Dataset: https://www.kaggle.com/datasets/muhammetvarl/laptop-price; dokumentasi scikit-learn; kurs Bank Indonesia 8 Desember 2026."
    prs.save(OUT / "Presentasi_Harga_Laptop_Ari_Fijaya.pptx")


if __name__ == "__main__":
    paper()
    slides()
    print("Makalah disederhanakan; PPT diringkas menjadi 12 slide yang bisa dibaca langsung.")
