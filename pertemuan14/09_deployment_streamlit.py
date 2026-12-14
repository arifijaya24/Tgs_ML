"""Jalankan: python -m streamlit run 09_deployment_streamlit.py"""
import importlib
import json
import joblib
import pandas as pd
import streamlit as st
import p14_common

# Proses Streamlit yang masih aktif bisa menyimpan modul dari proyek sebelumnya.
if getattr(p14_common, "PROJECT_VERSION", None) != "laptop-price-regression-v1":
    importlib.reload(p14_common)
from p14_common import BASE, FEATURES, SOURCE, PROJECT_VERSION, validate_input, split
from currency import CONFIG, IDR_PER_EUR, rupiah, prediction_output


def main():
    st.set_page_config(page_title="Prediksi Harga Laptop", page_icon="💻", layout="wide")
    st.title("Prediksi Harga Laptop")
    st.caption("Ari Fijaya · NPM: 202343500352 · Kelas: X7C")
    st.caption("P14 · Machine Learning Semester 6")
    path = BASE / "models/model_terbaik.joblib"
    meta_path = BASE / "reports/08_evaluasi_final.json"
    if not path.exists() or not meta_path.exists():
        st.info("Model laptop sedang disiapkan. Jika diperlukan, jalankan python run_all.py.")
        st.stop()
    metrics = json.loads(meta_path.read_text(encoding="utf-8"))
    if metrics.get("project_version") != PROJECT_VERSION:
        st.error("Model belum sesuai proyek harga laptop. Jalankan python run_all.py.")
        st.stop()
    model = joblib.load(path)
    training = split()[0]
    with st.sidebar:
        st.header("Hasil eksperimen")
        st.write("Model:", metrics["model_terpilih"])
        st.metric("Rata-rata galat test (MAE)", rupiah(metrics['mae_test'] * IDR_PER_EUR))
        st.metric("R-squared test", f"{metrics['r2_test']:.3f}")
        st.caption("MAE adalah rata-rata besar kesalahan pada data uji, bukan batas galat setiap laptop.")
        st.link_button("Dataset harga laptop Kaggle", SOURCE)
        st.caption(f"Kurs acuan 1 EUR = Rp {IDR_PER_EUR:,.2f}".replace(",", "_").replace(".", ",").replace("_", "."))
        st.caption(f"Titik tengah kurs jual/beli BI, {CONFIG['reference_date_label']}.")
        st.link_button("Sumber kurs Bank Indonesia", CONFIG["source"])
    st.write("Masukkan spesifikasi laptop untuk memperkirakan harganya.")
    st.info("Harga ditampilkan dalam rupiah melalui konversi harga dataset. Hasil bukan harga pasar Indonesia saat ini.")
    manual, batch = st.tabs(["Input spesifikasi", "Prediksi CSV"])
    labels = {"Company": "Merek", "TypeName": "Tipe laptop", "Cpu": "Prosesor", "Gpu": "GPU / kartu grafis", "Memory": "Penyimpanan", "OpSys": "Sistem operasi", "ScreenResolution": "Layar dan resolusi", "Ram": "RAM"}
    default = training.iloc[0]
    with manual:
        with st.form("laptop_input"):
            left, right = st.columns(2)
            values = {}
            for column, names in [(left, ["Company", "TypeName", "Cpu", "Ram", "Memory"]),
                                  (right, ["Gpu", "OpSys", "ScreenResolution"])]:
                with column:
                    for name in names:
                        choices = sorted(training[name].unique().tolist())
                        values[name] = st.selectbox(labels[name], choices, index=choices.index(default[name]))
            with right:
                values["Inches"] = st.number_input("Ukuran layar (inci)", min_value=5.0, max_value=30.0, value=float(default.Inches), step=.1)
                weight = st.number_input("Berat (kg)", min_value=.1, max_value=15.0, value=float(default.Weight.removesuffix("kg")), step=.05)
                values["Weight"] = f"{weight:g}kg"
            submitted = st.form_submit_button("Prediksi harga laptop")
        if submitted:
            try:
                frame = validate_input(pd.DataFrame([values], columns=FEATURES))
                prediction = float(model.predict(frame)[0])
                if prediction <= 0:
                    st.error("Konfigurasi di luar kemampuan model: estimasi tidak positif. Periksa spesifikasi.")
                else:
                    st.success(f"Perkiraan harga laptop: {rupiah(prediction * IDR_PER_EUR)}")
                    result = prediction_output(frame, [prediction])
                    st.download_button("Unduh hasil prediksi", result.to_csv(index=False).encode(), "hasil_prediksi_laptop_rupiah.csv", "text/csv")
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
    with batch:
        st.write("CSV berisi 10 kolom spesifikasi seperti template. Price_euros, laptop_ID, dan Product tidak diperlukan.")
        st.download_button("Unduh template CSV", training.head(3).to_csv(index=False).encode(), "template_laptop.csv", "text/csv")
        upload = st.file_uploader("Pilih CSV", type="csv")
        if upload is not None:
            try:
                frame = pd.read_csv(upload)
                inputs = validate_input(frame)
                result = prediction_output(frame, model.predict(inputs))
                if (result.predicted_price_idr <= 0).any():
                    st.warning("Sebagian estimasi tidak positif; konfigurasi tersebut perlu ditinjau ulang.")
                st.dataframe(result)
                st.download_button("Unduh prediksi CSV", result.to_csv(index=False).encode(), "prediksi_batch_laptop_rupiah.csv", "text/csv")
            except (ValueError, TypeError, pd.errors.ParserError) as exc:
                st.error(str(exc))
    st.caption("Estimasi akademik berdasarkan spesifikasi. Kombinasi komponen harus masuk akal; data tidak mencakup semua perangkat terbaru.")


if __name__ == "__main__":
    main()
