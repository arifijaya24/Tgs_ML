"""P14 Ari Fijaya: regresi harga laptop. Semua preprocessing dipelajari dalam CV."""
from pathlib import Path
import hashlib
import json
import platform
import re
import textwrap
import time

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, GroupKFold, GroupShuffleSplit, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

BASE = Path(__file__).resolve().parent
PROJECT_VERSION = "laptop-price-regression-v1"
SOURCE = "https://www.kaggle.com/datasets/muhammetvarl/laptop-price"
DATA = BASE / "datasets/laptop-price-source/laptop_price.csv"
TARGET = "Price_euros"
FEATURES = ["Company", "TypeName", "Inches", "ScreenResolution", "Cpu", "Ram", "Memory", "Gpu", "OpSys", "Weight"]
NUMERIC = ["Inches", "RamGB", "WeightKg", "CPU_GHz", "ResolutionX", "ResolutionY", "PPI",
           "Touchscreen", "IPS", "SSD_GB", "HDD_GB", "Flash_GB", "Hybrid_GB", "StorageTotalGB"]
CATEGORICAL = ["Company", "TypeName", "CPUFamily", "Gpu", "OpSys"]
STAGES = ["01_data_understanding", "02_data_EDA", "03_data_preprocessing", "04_feature_engineering",
          "05_training_3_algoritma", "06_hyperparameter_tuning", "07_evaluasi_model",
          "08_pemilihan_model_terbaik", "09_deployment_streamlit"]
SLUGS = {"Decision Tree": "decision_tree", "Random Forest": "random_forest", "SVR": "svr"}
SCORING = {"mae": "neg_mean_absolute_error", "rmse": "neg_root_mean_squared_error", "r2": "r2"}
MEMORY_PATTERN = r"(\d+(?:\.\d+)?)\s*(GB|TB)\s*(SSD|HDD|Flash Storage|Hybrid)"


def dirs():
    for name in ("reports", "models", "figures", "datasets/processed", "laporan"):
        (BASE / name).mkdir(parents=True, exist_ok=True)


def save_json(name, value):
    (BASE / "reports" / name).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def validate_input(frame):
    if frame.empty or len(frame) > 10000:
        raise ValueError("CSV harus berisi 1-10.000 baris.")
    missing = set(FEATURES) - set(frame.columns)
    if missing:
        raise ValueError("Kolom belum lengkap: " + ", ".join(sorted(missing)))
    result = frame[FEATURES].copy()
    if result.isna().any().any():
        raise ValueError("Semua spesifikasi wajib diisi; terdapat nilai kosong.")
    result["Inches"] = pd.to_numeric(result["Inches"], errors="raise")
    if not result.Inches.between(5, 30).all():
        raise ValueError("Ukuran layar harus antara 5 dan 30 inci.")
    for name in set(FEATURES) - {"Inches"}:
        result[name] = result[name].astype(str).str.strip()
        if result[name].eq("").any():
            raise ValueError(f"{name} tidak boleh kosong.")
    patterns = {"Ram": r"\d+(?:\.\d+)?GB", "Weight": r"\d+(?:\.\d+)?kg"}
    for name, pattern in patterns.items():
        if not result[name].str.fullmatch(pattern).all():
            raise ValueError(f"Format {name} tidak sesuai. Contoh: 8GB untuk Ram, 1.8kg untuk Weight.")
    ram = result.Ram.str.removesuffix("GB").astype(float)
    weight = result.Weight.str.removesuffix("kg").astype(float)
    if not ram.between(1, 256).all() or not weight.between(.1, 15).all():
        raise ValueError("RAM harus 1-256 GB dan berat 0,1-15 kg.")
    resolution = result.ScreenResolution.str.extract(r"(\d+)x(\d+)")
    if resolution.isna().any().any() or not resolution.astype(float).gt(0).all().all():
        raise ValueError("Resolusi layar wajib memuat format seperti 1920x1080.")
    ghz = result.Cpu.str.extract(r"(\d+(?:\.\d+)?)GHz", expand=False)
    if ghz.isna().any() or not ghz.astype(float).between(.1, 10).all():
        raise ValueError("CPU wajib mencantumkan frekuensi, misalnya Intel Core i5 7200U 2.5GHz.")
    for value in result.Memory:
        for part in value.split("+"):
            match = re.fullmatch(MEMORY_PATTERN, part.strip())
            if match is None or float(match.group(1)) <= 0:
                raise ValueError("Format Memory tidak valid. Contoh: 256GB SSD + 1TB HDD.")
    return result


def raw():
    # Encoding sumber Kaggle dipertahankan; Product memuat karakter non-UTF8.
    frame = pd.read_csv(DATA, encoding="latin-1")
    if set(frame.columns) != set(FEATURES + ["laptop_ID", "Product", TARGET]):
        raise ValueError("Skema CSV tidak sesuai Laptop Price Kaggle.")
    validate_input(frame[FEATURES])
    if not np.isfinite(frame[TARGET]).all() or not frame[TARGET].gt(0).all():
        raise ValueError("Price_euros harus berupa angka positif.")
    return frame


def clean():
    # ID dan nama produk bukan prediktor. Duplikat specs+harga dibuang.
    return raw().drop_duplicates(subset=FEATURES + [TARGET]).reset_index(drop=True)


class LaptopFeatures(BaseEstimator, TransformerMixin):
    """Parsing deterministik per baris tanpa melihat harga atau statistik dataset."""
    def fit(self, X, y=None):
        self.feature_names_in_ = np.asarray(FEATURES, dtype=object)
        return self

    def transform(self, X):
        result = X[["Company", "TypeName", "Inches", "Gpu", "OpSys"]].copy()
        result["Inches"] = pd.to_numeric(result.Inches)
        result["RamGB"] = X.Ram.str.removesuffix("GB").astype(float)
        result["WeightKg"] = X.Weight.str.removesuffix("kg").astype(float)
        result["CPU_GHz"] = X.Cpu.str.extract(r"(\d+(?:\.\d+)?)GHz", expand=False).astype(float)
        # Model CPU lengkap, tanpa suffix frekuensi, tetap membawa generasi/seri.
        result["CPUFamily"] = X.Cpu.str.replace(r"\s+\d+(?:\.\d+)?GHz$", "", regex=True)
        resolution = X.ScreenResolution.str.extract(r"(\d+)x(\d+)").astype(float)
        result["ResolutionX"], result["ResolutionY"] = resolution[0], resolution[1]
        result["PPI"] = np.hypot(resolution[0], resolution[1]) / result.Inches
        result["Touchscreen"] = X.ScreenResolution.str.contains("Touchscreen", case=False).astype(int)
        result["IPS"] = X.ScreenResolution.str.contains("IPS", case=False).astype(int)
        capacities = X.Memory.map(lambda value: re.findall(MEMORY_PATTERN, value))
        for kind in ("SSD", "HDD", "Flash", "Hybrid"):
            # Konvensi kapasitas desimal: 1TB = 1000GB sesuai label disk.
            result[kind + "_GB"] = [sum(float(amount) * (1000 if unit == "TB" else 1)
                                       for amount, unit, label in parts if label.split()[0] == kind)
                                   for parts in capacities]
        result["StorageTotalGB"] = result[["SSD_GB", "HDD_GB", "Flash_GB", "Hybrid_GB"]].sum(axis=1)
        return result[NUMERIC + CATEGORICAL]

    def get_feature_names_out(self, input_features=None):
        return np.asarray(NUMERIC + CATEGORICAL, dtype=object)


def groups(x):
    # Profil berbeda format tetapi hasil parsing sama juga tetap satu kelompok.
    parsed = LaptopFeatures().fit_transform(x)
    return pd.util.hash_pandas_object(parsed, index=False).to_numpy()


def split():
    frame = clean()
    x, y = frame[FEATURES], frame[TARGET]
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42).split(x, y, groups(x)))
    return x.iloc[train], x.iloc[test], y.iloc[train], y.iloc[test]


def cv(x, y):
    return list(GroupKFold(n_splits=5, shuffle=True, random_state=42).split(x, y, groups(x)))


def pipeline(name):
    estimators = {
        "Decision Tree": DecisionTreeRegressor(random_state=42),
        "Random Forest": RandomForestRegressor(n_estimators=100, n_jobs=1, random_state=42),
        "SVR": SVR(C=10, epsilon=.1),
    }
    numeric = [("imputer", SimpleImputer(strategy="median"))]
    if name == "SVR":
        numeric.append(("scaler", StandardScaler()))
    preprocessor = ColumnTransformer([
        ("numeric", Pipeline(numeric), NUMERIC),
        ("categorical", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                                  ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), CATEGORICAL),
    ])
    model = Pipeline([("features", LaptopFeatures()), ("preprocessor", preprocessor), ("model", estimators[name])])
    # Skala target dipelajari ulang dalam setiap fold, prediksi dikembalikan ke EUR.
    return TransformedTargetRegressor(regressor=model, transformer=StandardScaler())


def parameter_grid(name):
    prefix = "regressor__model__"
    grids = {
        "Decision Tree": {"max_depth": [8, 16, None], "min_samples_leaf": [1, 3]},
        "Random Forest": {"n_estimators": [100], "max_depth": [None, 16], "min_samples_leaf": [1, 2], "max_features": [1.0, .8]},
        "SVR": {"C": [1, 10, 100], "epsilon": [.05, .1], "gamma": ["scale"]},
    }
    return {prefix + key: values for key, values in grids[name].items()}


def chart(stage, name, fig):
    folder = BASE / "figures" / STAGES[stage-1]
    folder.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(folder / (name + ".png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def stage01():
    df = raw()
    print(df.head().to_string(index=False))
    df.info()
    summary = {"dataset": SOURCE, "raw_rows": len(df), "dataset_columns": df.shape[1],
               "input_features": FEATURES, "target": TARGET, "currency": "EUR",
               "missing_values": int(df.isna().sum().sum()), "duplicate_specs_and_price": int(df.duplicated(FEATURES + [TARGET]).sum()),
               "clean_rows": len(clean()), "price_min": float(df[TARGET].min()), "price_max": float(df[TARGET].max()),
               "sha256": hashlib.sha256(DATA.read_bytes()).hexdigest()}
    save_json("01_data_summary.json", summary)
    df.describe(include="all").T.to_csv(BASE / "reports/01_statistik_deskriptif.csv")
    df.isna().sum().rename("missing").to_csv(BASE / "reports/01_missing_values.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    df[TARGET].hist(bins=35, ax=ax, color="#2563a6")
    ax.set(title="Distribusi harga laptop pada dataset", xlabel="Harga (EUR)", ylabel="Jumlah laptop")
    chart(1, "01_distribusi_harga", fig)
    print(json.dumps(summary, indent=2))


def stage02():
    x, _, y, _ = split()
    parsed = LaptopFeatures().fit_transform(x)
    parsed[TARGET] = y
    parsed.groupby("Company")[TARGET].agg(["count", "mean", "median"]).to_csv(BASE / "reports/02_harga_per_merek_train.csv")
    corr = parsed[NUMERIC + [TARGET]].corr()
    corr.to_csv(BASE / "reports/02_korelasi_train.csv")
    fig, ax = plt.subplots(figsize=(11, 8))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=75, ha="right")
    ax.set_yticks(range(len(corr)), corr.index)
    fig.colorbar(im, ax=ax)
    ax.set_title("Korelasi fitur numerik dan harga (train)")
    chart(2, "01_korelasi_train", fig)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    for ax, name in zip(axes, ["RamGB", "SSD_GB"]):
        ax.scatter(parsed[name], y, s=12, alpha=.4)
        ax.set(xlabel=name, ylabel="Harga (EUR)", title=f"{name} vs harga (train)")
    chart(2, "02_spesifikasi_vs_harga", fig)
    fig, ax = plt.subplots(figsize=(9, 5))
    parsed.groupby("Company")[TARGET].median().sort_values().plot.barh(ax=ax)
    ax.set(title="Median harga per merek (train)", xlabel="EUR")
    chart(2, "03_median_merek", fig)
    print("EDA fitur hanya pada training. Asosiasi tidak membuktikan sebab akibat.")


def stage03():
    x, xt, y, yt = split()
    for name, part in {"X_train": x, "X_test": xt, "y_train": y, "y_test": yt}.items():
        part.to_csv(BASE / "datasets/processed" / (name + ".csv"), index=False)
    assert not set(groups(x)) & set(groups(xt))
    summary = {"raw_rows": len(raw()), "removed_duplicate_specs_and_price": len(raw())-len(clean()),
               "n_train": len(x), "n_test": len(xt), "seed": 42,
               "split": "GroupShuffleSplit 80:20 berdasarkan profil hasil parsing; proporsi baris dapat sedikit berbeda",
               "cv": "GroupKFold 5-fold pada training; profil identik selalu dalam kelompok sama",
               "excluded": ["laptop_ID", "Product", TARGET],
               "imputation": "median numerik, most_frequent kategori; fit dalam fold",
               "encoding": "OneHotEncoder handle_unknown=ignore; fit dalam fold",
               "scaling": "StandardScaler fitur numerik khusus SVR; target distandarkan dalam wrapper semua model",
               "outliers": "Harga ekstrem dipertahankan karena laptop premium dapat valid"}
    save_json("03_preprocessing.json", summary)
    parsed = LaptopFeatures().fit_transform(x)[NUMERIC]
    q1, q3 = parsed.quantile(.25), parsed.quantile(.75)
    ((parsed < q1-1.5*(q3-q1)) | (parsed > q3+1.5*(q3-q1))).sum().to_csv(BASE / "reports/03_outlier_iqr_train.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(y, bins=25, density=True, alpha=.6, label="Train")
    ax.hist(yt, bins=25, density=True, alpha=.6, label="Holdout")
    ax.set(title="Distribusi harga pada split", xlabel="Harga (EUR)", ylabel="Densitas")
    ax.legend()
    chart(3, "01_distribusi_split", fig)
    print(json.dumps(summary, indent=2))


def stage04():
    x, _, y, _ = split()
    parsed = LaptopFeatures().fit_transform(x)
    parsed.head(25).to_csv(BASE / "reports/04_train_features_preview.csv", index=False)
    dictionary = pd.DataFrame([
        ("RamGB", "hapus suffix GB", "RAM numerik"), ("WeightKg", "hapus suffix kg", "berat numerik"),
        ("CPU_GHz", "ekstrak angka GHz dari Cpu", "frekuensi CPU"), ("CPUFamily", "hapus suffix frekuensi dari Cpu", "model CPU"),
        ("ResolutionX/ResolutionY", "ekstrak lebar x tinggi", "resolusi layar"),
        ("PPI", "sqrt(ResolutionX^2 + ResolutionY^2) / Inches", "kerapatan piksel"),
        ("Touchscreen/IPS", "indikator kata Touchscreen/IPS", "teknologi layar"),
        ("SSD_GB/HDD_GB/Flash_GB/Hybrid_GB", "jumlah kapasitas per jenis; 1TB=1000GB", "jenis dan kapasitas penyimpanan"),
        ("StorageTotalGB", "SSD_GB + HDD_GB + Flash_GB + Hybrid_GB", "kapasitas total"),
    ], columns=["fitur", "rumus", "alasan"])
    dictionary.to_csv(BASE / "reports/04_feature_dictionary.csv", index=False)
    ranking = parsed[NUMERIC].corrwith(y).abs().sort_values(ascending=False).rename("abs_pearson_train")
    ranking.to_csv(BASE / "reports/04_feature_ranking_train.csv")
    fig, ax = plt.subplots(figsize=(9, 5))
    ranking.sort_values().plot.barh(ax=ax)
    ax.set(title="Korelasi absolut fitur dengan harga (train)", xlabel="|Pearson r|; analisis eksplorasi")
    chart(4, "01_ranking_fitur", fig)
    print(dictionary.to_string(index=False))
    print("10 input mentah menjadi 14 fitur numerik dan 5 kategori sebelum one-hot encoding.")


def score_chart(stage, table, filename):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(table.model, table.mae_cv_mean, yerr=table.mae_cv_std, capsize=5, color="#2563a6")
    ax.set(title="MAE grouped 5-fold CV training (lebih kecil lebih baik)", ylabel="MAE (EUR; mean +/- std)")
    chart(stage, filename, fig)


def stage05():
    x, _, y, _ = split()
    folds = cv(x, y)
    records = []
    for name, slug in SLUGS.items():
        print("Baseline:", name, flush=True)
        model = pipeline(name)
        scores = cross_validate(model, x, y, cv=folds, scoring=SCORING, error_score="raise")
        row = {"model": name, "mae_cv_mean": float(-scores["test_mae"].mean()),
               "mae_cv_std": float(scores["test_mae"].std()), "rmse_cv_mean": float(-scores["test_rmse"].mean()),
               "r2_cv_mean": float(scores["test_r2"].mean()), "fit_seconds": float(scores["fit_time"].mean())}
        row.update({f"mae_fold_{i+1}": float(-v) for i, v in enumerate(scores["test_mae"])})
        records.append(row)
        model.fit(x, y)
        joblib.dump(model, BASE / "models" / f"05_baseline_{slug}.joblib")
    table = pd.DataFrame(records).sort_values("mae_cv_mean")
    table.to_csv(BASE / "reports/05_baseline_cv.csv", index=False)
    dummy = cross_validate(DummyRegressor(strategy="median"), np.zeros((len(x), 1)), y, cv=folds, scoring=SCORING)
    save_json("05_dummy_baseline.json", {"strategy": "median", "mae_cv": float(-dummy["test_mae"].mean()), "rmse_cv": float(-dummy["test_rmse"].mean())})
    score_chart(5, table, "01_baseline_mae")
    print(table.to_string(index=False))


def stage06():
    x, _, y, _ = split()
    folds = cv(x, y)
    records = []
    for name, slug in SLUGS.items():
        print("GridSearchCV:", name, flush=True)
        search = GridSearchCV(pipeline(name), parameter_grid(name), scoring=SCORING, refit="mae", cv=folds, n_jobs=1, error_score="raise")
        started = time.perf_counter()
        search.fit(x, y)
        i, result = search.best_index_, search.cv_results_
        records.append({"model": name, "mae_cv_mean": float(-result["mean_test_mae"][i]),
                        "mae_cv_std": float(result["std_test_mae"][i]), "rmse_cv_mean": float(-result["mean_test_rmse"][i]),
                        "r2_cv_mean": float(result["mean_test_r2"][i]), "best_params": json.dumps(search.best_params_),
                        "n_candidates": len(result["params"]), "search_seconds": time.perf_counter()-started})
        pd.DataFrame(result).to_csv(BASE / "reports" / f"06_grid_{slug}.csv", index=False)
        joblib.dump(search.best_estimator_, BASE / "models" / f"06_tuned_{slug}.joblib")
    table = pd.DataFrame(records).sort_values("mae_cv_mean")
    table.to_csv(BASE / "reports/06_tuned_cv.csv", index=False)
    score_chart(6, table, "01_tuned_mae")
    print(table.to_string(index=False))


def stage07():
    base = pd.read_csv(BASE / "reports/05_baseline_cv.csv")
    tuned = pd.read_csv(BASE / "reports/06_tuned_cv.csv")
    compared = base.merge(tuned, on="model", suffixes=("_baseline", "_tuned"))
    compared["penurunan_mae"] = compared.mae_cv_mean_baseline - compared.mae_cv_mean_tuned
    compared.to_csv(BASE / "reports/07_perbandingan_model_cv.csv", index=False)
    fig, ax = plt.subplots(figsize=(9, 4))
    compared.set_index("model")[["mae_cv_mean_baseline", "mae_cv_mean_tuned"]].plot.bar(ax=ax, rot=0)
    ax.set(title="Baseline vs tuning (grouped CV training)", ylabel="MAE (EUR; lebih rendah lebih baik)")
    chart(7, "01_perbandingan_mae", fig)
    print(compared[["model", "mae_cv_mean_baseline", "mae_cv_mean_tuned", "penurunan_mae"]].to_string(index=False))
    print("Pencarian parameter bisa membuat skor CV optimistis. Holdout dinilai setelah pemilihan.")


def stage08():
    tables = []
    for stage, name in [("05_baseline", "baseline"), ("06_tuned", "tuned")]:
        table = pd.read_csv(BASE / "reports" / f"{stage}_cv.csv")
        table["variant"], table["file_prefix"] = name, stage
        tables.append(table)
    candidates = pd.concat(tables).sort_values(["mae_cv_mean", "rmse_cv_mean", "model", "variant"])
    winner = candidates.iloc[0]
    model = joblib.load(BASE / "models" / f"{winner['file_prefix']}_{SLUGS[winner['model']]}.joblib")
    x, xt, y, yt = split()
    predicted = model.predict(xt)
    dummy_prediction = np.full(len(yt), float(y.median()))
    metrics = {"model_terpilih": winner["model"], "variant": winner["variant"], "dataset": SOURCE,
               "task": "regression", "target": TARGET, "currency": "EUR", "project_version": PROJECT_VERSION,
               "selection": "MAE grouped 5-fold CV train terkecil dari baseline dan tuning; tie-break RMSE, nama, variant",
               "cv_mae": float(winner.mae_cv_mean), "cv_mae_std": float(winner.mae_cv_std),
               "cv_rmse": float(winner.rmse_cv_mean), "cv_r2": float(winner.r2_cv_mean),
               "mae_test": float(mean_absolute_error(yt, predicted)), "rmse_test": float(root_mean_squared_error(yt, predicted)),
               "r2_test": float(r2_score(yt, predicted)), "dummy_mae_test": float(mean_absolute_error(yt, dummy_prediction)),
               "n_train": len(x), "n_test": len(xt), "input_features": FEATURES,
               "n_features_after_encoding": len(model.regressor_.named_steps["preprocessor"].get_feature_names_out()),
               "best_params": json.loads(winner.best_params) if isinstance(winner.get("best_params"), str) else "baseline defaults",
               "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
               "versions": {"python": platform.python_version(), "sklearn": sklearn.__version__, "pandas": pd.__version__, "numpy": np.__version__, "joblib": joblib.__version__}}
    save_json("08_evaluasi_final.json", metrics)
    joblib.dump(model, BASE / "models/model_terbaik.joblib")
    predictions = xt.copy()
    predictions["actual_price_eur"] = yt
    predictions["predicted_price_eur"] = predicted
    predictions["residual_eur"] = np.asarray(yt) - predicted
    predictions["absolute_error_eur"] = np.abs(np.asarray(yt) - predicted)
    predictions.to_csv(BASE / "reports/08_test_predictions.csv", index_label="clean_row_index")
    pd.DataFrame([metrics]).drop(columns=["versions", "input_features", "best_params"]).to_csv(BASE / "reports/08_metrik_regresi.csv", index=False)
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.scatter(yt, predicted, s=18, alpha=.6)
    lo, hi = min(yt.min(), predicted.min()), max(yt.max(), predicted.max())
    ax.plot([lo, hi], [lo, hi], "--", color="gray")
    ax.set(title=f"Aktual vs prediksi holdout: {winner['model']}", xlabel="Aktual (EUR)", ylabel="Prediksi (EUR)")
    chart(8, "01_aktual_vs_prediksi", fig)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].scatter(predicted, np.asarray(yt)-predicted, s=18, alpha=.6)
    axes[0].axhline(0, color="gray", linestyle="--")
    axes[0].set(xlabel="Prediksi (EUR)", ylabel="Aktual - prediksi (EUR)", title="Residual holdout")
    axes[1].hist(np.asarray(yt)-predicted, bins=25)
    axes[1].set(xlabel="Residual (EUR)", ylabel="Jumlah", title="Distribusi residual")
    chart(8, "02_residual", fig)
    imp = permutation_importance(model, xt, yt, scoring="neg_mean_absolute_error", n_repeats=5, random_state=42)
    importance = pd.DataFrame({"feature": FEATURES, "increase_mae_eur": imp.importances_mean, "std": imp.importances_std}).sort_values("increase_mae_eur", ascending=False)
    importance.to_csv(BASE / "reports/08_permutation_importance.csv", index=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    top = importance.sort_values("increase_mae_eur")
    ax.barh(top.feature, top.increase_mae_eur, xerr=top["std"])
    ax.set(title="Permutation importance holdout", xlabel="Kenaikan MAE (EUR); interpretasi setelah pemilihan")
    chart(8, "03_permutation_importance", fig)
    write_report(metrics)
    print(json.dumps(metrics, indent=2))


def write_report(m):
    summary = json.loads((BASE / "reports/01_data_summary.json").read_text(encoding="utf-8"))
    sections = [
        ("Abstrak", f"Penelitian ini membandingkan Decision Tree Regressor, Random Forest Regressor, dan Support Vector Regression untuk memprediksi harga laptop dalam euro. Model terpilih {m['model_terpilih']} ({m['variant']}) mendapat MAE CV {m['cv_mae']:.2f} +/- {m['cv_mae_std']:.2f} EUR. Holdout menghasilkan MAE {m['mae_test']:.2f} EUR, RMSE {m['rmse_test']:.2f} EUR, dan R-squared {m['r2_test']:.4f}."),
        ("1. Pendahuluan", "Harga laptop diperkirakan dari spesifikasi perangkat. Target Price_euros bersifat numerik kontinu, sehingga penelitian memakai regresi. MAE menjadi metrik pemilihan karena menyatakan rata-rata besar kesalahan dalam satuan harga. Penelitian ini memakai data historis Kaggle dan bukan daftar harga laptop Indonesia saat ini."),
        ("2. Dataset", f"Laptop Price dari Kaggle (muhammetvarl) memiliki {summary['raw_rows']} baris dan {summary['dataset_columns']} kolom. Terdapat {summary['missing_values']} missing value; {summary['duplicate_specs_and_price']} duplikat spesifikasi dan harga dibuang sehingga tersisa {summary['clean_rows']} baris. Target berkisar {summary['price_min']:.2f}-{summary['price_max']:.2f} EUR. Sepuluh spesifikasi digunakan; laptop_ID dan Product dikeluarkan. CSV asli dan arsip sumber dipertahankan. Sumber: {SOURCE}"),
        ("3. Preprocessing dan Split", f"GroupShuffleSplit seed 42 memisahkan profil spesifikasi hasil parsing menjadi {m['n_train']} train dan {m['n_test']} test. Profil identik selalu di partisi sama, walaupun harga berbeda. CV memakai GroupKFold 5-fold training dengan kelompok yang sama. Harga tidak menjadi fitur maupun dasar pembentukan kelompok. Imputasi median/kategori, one-hot encoding dan scaling dipelajari di dalam fold. Outlier harga dipertahankan karena laptop premium mungkin valid."),
        ("4. Rekayasa Fitur dan Model", "RAM dan berat diubah ke numerik. CPU dipisah menjadi model dan GHz. Layar menjadi resolusi X/Y, PPI, Touchscreen, dan IPS. Penyimpanan dijumlah per jenis SSD, HDD, Flash, Hybrid; 1TB=1000GB. Sepuluh input menjadi 14 fitur numerik dan 5 kategori sebelum encoding. StandardScaler fitur numerik dipakai pada SVR. Semua model dibungkus TransformedTargetRegressor dengan StandardScaler target, fit dalam fold, dan prediksi dikembalikan ke EUR."),
        ("5. Eksperimen dan Pemilihan", "Decision Tree, Random Forest, dan SVR dinilai pada fold yang sama. GridSearchCV menguji 6, 8, dan 6 kandidat masing-masing; set parameter memasukkan konfigurasi baseline. Kandidat baseline serta tuning dibandingkan berdasarkan MAE CV terkecil, diikuti RMSE untuk seri. DummyRegressor median menjadi pembanding. Holdout baru digunakan setelah pemilihan, tanpa pemilihan ulang. Pencarian parameter dapat membuat skor CV optimistis."),
        ("6. Hasil dan Pembahasan", f"Model terpilih {m['model_terpilih']} ({m['variant']}). Parameter: {json.dumps(m['best_params'])}. MAE holdout {m['mae_test']:.2f} EUR, RMSE {m['rmse_test']:.2f} EUR, R-squared {m['r2_test']:.4f}. Dummy median mendapat MAE {m['dummy_mae_test']:.2f} EUR. MAE adalah rata-rata besar kesalahan, bukan batas galat setiap prediksi. RMSE lebih sensitif terhadap kesalahan besar. R-squared bukan persentase akurasi. Grafik residual dan permutation importance digunakan untuk interpretasi, bukan pemilihan ulang."),
        ("7. Deployment", "Aplikasi Streamlit menerima merek, tipe, layar, CPU, RAM, penyimpanan, GPU, sistem operasi, dan berat. Pipeline menggunakan satuan EUR asli. Tampilan prediksi, MAE, dan CSV dikonversi ke rupiah menggunakan kurs tetap 1 EUR = Rp 19.928,78, titik tengah jual/beli Bank Indonesia tanggal 8 Desember 2026. Acuan tersimpan di currency_config.json dan tercantum di aplikasi/unduhan. Harga rupiah dibulatkan ke satu rupiah. Ini konversi dataset historis, bukan harga pasar Indonesia terkini. Sumber kurs: https://www.bi.go.id/en/statistik/informasi-kurs/transaksi-bi/transaksi-bi/Default.aspx"),
        ("8. Kesimpulan dan Batasan", f"{m['model_terpilih']} dipilih dari kandidat yang diuji berdasarkan MAE CV training. Hasil hanya mewakili pembagian data ini; perlu validasi eksternal pada perangkat serta harga terbaru. Fitur CPU/GPU kategori baru ditangani encoder tetapi prediksinya belum tervalidasi. Ablation rekayasa fitur dan uji kestabilan beberapa split belum dilakukan. Importance tidak membuktikan sebab akibat atau menyatakan harga jual yang pasti."),
        ("Daftar Pustaka", f"muhammetvarl. Laptop Price [Dataset]. Kaggle. {SOURCE}. Diakses 8 Desember 2026.\nDokumentasi scikit-learn: https://scikit-learn.org/stable/")]
    title = "Prediksi Harga Laptop Menggunakan Decision Tree, Random Forest, dan Support Vector Regression"
    body = f"# {title}\n\nNama: Ari Fijaya  \nNPM: 202343500352  \nKelas: X7C  \nMachine Learning Semester 6 | P14\n\n"
    body += "\n\n".join(f"## {heading}\n\n{text}" for heading, text in sections)
    (BASE / "reports/08_ringkasan_laporan.md").write_text(body, encoding="utf-8")
    with PdfPages(BASE / "reports/08_ringkasan_laporan.pdf") as pdf:
        for i in range(0, len(sections), 2):
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.text(.09, .95, "P14 | Ari Fijaya | Prediksi Harga Laptop", fontsize=14, weight="bold")
            fig.text(.09, .918, "NPM: 202343500352 | Kelas: X7C", fontsize=11)
            ypos = .88
            for heading, text in sections[i:i+2]:
                fig.text(.09, ypos, heading, fontsize=12, weight="bold")
                wrapped = "\n".join(textwrap.fill(p, width=88) for p in text.splitlines())
                fig.text(.09, ypos-.035, wrapped, fontsize=10, va="top", linespacing=1.6)
                ypos -= .42
            pdf.savefig(fig)
            plt.close(fig)
        for filename in ["05_baseline_cv.csv", "06_tuned_cv.csv"]:
            df = pd.read_csv(BASE / "reports" / filename)[["model", "mae_cv_mean", "mae_cv_std", "rmse_cv_mean", "r2_cv_mean"]]
            fig, ax = plt.subplots(figsize=(11.69, 8.27))
            ax.axis("off")
            ax.set_title(filename, pad=20)
            tab = ax.table(cellText=df.round(4).values, colLabels=df.columns, loc="center")
            tab.auto_set_font_size(False)
            tab.set_fontsize(9)
            tab.scale(1, 2)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
        for path in sorted((BASE / "figures").rglob("*.png")):
            fig, ax = plt.subplots(figsize=(11.69, 8.27))
            ax.imshow(plt.imread(path))
            ax.axis("off")
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


def run_stage(number):
    dirs()
    print(f"=== {STAGES[number-1]} ===", flush=True)
    globals()[f"stage{number:02d}"]()
    try:
        from IPython import get_ipython
        if get_ipython() is not None:
            from IPython.display import Image, display
            for path in sorted((BASE / "figures" / STAGES[number-1]).glob("*.png")):
                display(Image(filename=str(path)))
    except ImportError:
        pass
