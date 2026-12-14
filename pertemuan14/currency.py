"""Konversi hasil model EUR ke IDR memakai kurs acuan yang terdokumentasi."""
import json
from pathlib import Path
import numpy as np

CONFIG = json.loads(Path(__file__).with_name("currency_config.json").read_text(encoding="utf-8"))
IDR_PER_EUR = float(CONFIG["idr_per_eur"])


def rupiah(amount):
    return "Rp " + f"{amount:,.0f}".replace(",", ".")


def prediction_output(frame, predicted_eur):
    result = frame.copy()
    # Kolom harga sumber dari CSV unggahan ikut dikonversi agar tidak ambigu.
    if "Price_euros" in result.columns:
        import pandas as pd
        result["actual_price_idr"] = (pd.to_numeric(result.pop("Price_euros"), errors="raise") * IDR_PER_EUR).round().astype("int64")
    result["predicted_price_idr"] = np.rint(np.asarray(predicted_eur) * IDR_PER_EUR).astype("int64")
    result["exchange_rate_idr_per_eur"] = IDR_PER_EUR
    result["exchange_rate_date"] = CONFIG["reference_date"]
    return result
