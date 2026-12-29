# Sel 32 | Definisi pembersihan untuk data latih, data uji, dan pesanan baru
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import check_is_fitted

MASUKAN = [
    "customer_city", "customer_segment", "account_age_months",
    "preferred_contact_channel", "product_category", "product_weight_kg",
    "package_size", "product_certification", "order_priority", "order_value_band",
    "payment_method", "order_date", "shipping_method", "promised_delivery_days",
    "locker_distance_km"
]
NUMERIK = ["product_weight_kg", "locker_distance_km", "promised_delivery_days"]
KATEGORI = [c for c in MASUKAN if c not in NUMERIK + ["order_date"]]
KATEGORI += ["bulan_pesan", "hari_pekan"]

def rapikan_pesanan(X):
    """Aturan per baris. Hanya kolom dalam daftar MASUKAN yang dibaca."""
    z = X.loc[:, MASUKAN].copy()
    for c in MASUKAN:
        s = z[c].astype("string").str.strip().str.lower()
        z[c] = s.mask(s.isin(["", "?", "-", "tidak diisi"]))
    z["order_value_band"] = z["order_value_band"].replace("oct-49", "10-49")

    usia = z["account_age_months"].str.replace(r"\s+months?$", "", regex=True)
    z["account_age_months"] = usia.where(usia.str.fullmatch(r"\d+|<1|>20", na=False))
    tgl = pd.to_datetime(z["order_date"], format="%m/%d/%Y", errors="coerce")
    z["bulan_pesan"] = tgl.dt.month.astype("Int64").astype("string")
    z["hari_pekan"] = tgl.dt.dayofweek.astype("Int64").astype("string")

    for c in NUMERIK:
        v = pd.to_numeric(z[c], errors="coerce").astype(float)
        z[c] = v.where(np.isfinite(v))
    z["product_weight_kg"] = z.product_weight_kg.where(z.product_weight_kg > 0)
    z["locker_distance_km"] = z.locker_distance_km.where(z.locker_distance_km >= 0)
    hari = z["promised_delivery_days"]
    nol_sah = hari.eq(0) & z.shipping_method.eq("same day").fillna(False)
    z["promised_delivery_days"] = hari.where((hari.gt(0) & hari.mod(1).eq(0)) | nol_sah)

    # SimpleImputer memakai np.nan untuk menandai nilai teks yang hilang.
    for c in KATEGORI:
        z[c] = z[c].astype(object).where(z[c].notna(), np.nan)
    return z[NUMERIK + KATEGORI]

class BatasAtas(TransformerMixin, BaseEstimator):
    """Batasi ekor atas berat dan jarak dengan kuantil dari data fit."""
    def __init__(self, kuantil=0.99):
        self.kuantil = kuantil

    def fit(self, X, y=None):
        self.feature_names_in_ = np.array(X.columns, dtype=object)
        self.n_features_in_ = X.shape[1]
        self.batas_ = X[["product_weight_kg", "locker_distance_km"]].quantile(self.kuantil)
        return self

    def transform(self, X):
        check_is_fitted(self, "batas_")
        z = X.copy()
        for c, batas in self.batas_.items():
            z[c] = z[c].clip(upper=batas)
        return z

    def get_feature_names_out(self, input_features=None):
        check_is_fitted(self, "feature_names_in_")
        return self.feature_names_in_.copy()
