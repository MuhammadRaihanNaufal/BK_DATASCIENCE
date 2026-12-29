# Sel 75 | Membuat pemuat model, contoh buatan dan pemeriksa masukan
"""Pemuatan dan prediksi lokal. Tidak ada pelatihan ulang di aplikasi."""
from datetime import datetime
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import json
import math

import joblib
import pandas as pd

import fitur_retur as fr

LOKASI = Path(__file__).resolve().parent
# Contoh buatan. Tanpa identitas atau label pesanan asli.
CONTOH = {
    "A": {
        "customer_city": "singapore", "customer_segment": "consumer",
        "account_age_months": "1", "preferred_contact_channel": "email",
        "product_category": "fashion", "product_weight_kg": 0.65,
        "package_size": "small", "product_certification": None,
        "order_priority": "low", "order_value_band": "50-99",
        "payment_method": "digital wallet", "order_date": "10/19/2026",
        "shipping_method": "international", "promised_delivery_days": 9,
        "locker_distance_km": 3.2,
    },
    "B": {
        "customer_city": "london", "customer_segment": "enterprise",
        "account_age_months": ">20", "preferred_contact_channel": "app push",
        "product_category": "sports & fitness", "product_weight_kg": 0.42,
        "package_size": "small", "product_certification": None,
        "order_priority": "high", "order_value_band": "10-49",
        "payment_method": "credit card", "order_date": "03/10/2026",
        "shipping_method": "same day", "promised_delivery_days": 0,
        "locker_distance_km": 1.4,
    },
}


def muat():
    """Baca hanya pasangan berkas tepercaya yang disertakan dalam paket."""
    info = json.loads((LOKASI / "ringkasan.json").read_text(encoding="utf-8"))
    if info["fitur"] != fr.MASUKAN:
        raise ValueError("Daftar masukan berbeda. Gunakan berkas dari satu ekspor.")
    for nama in ("fitur_retur.py", "model_retur.joblib"):
        isi = (LOKASI / nama).read_bytes()
        # Git di Windows dapat memakai CRLF setelah checkout.
        if nama.endswith(".py"):
            isi = isi.replace(b"\r\n", b"\n")
        if sha256(isi).hexdigest() != info["sha256"][nama]:
            raise ValueError(f"Berkas {nama} berubah. Ambil salinan dari ekspor yang sama.")
    berbeda = [k for k, v in info["versi"].items() if version(k) != v]
    if berbeda:
        raise ValueError("Pasang ulang requirements.txt. Versi berbeda pada " + ", ".join(berbeda))
    pipa = joblib.load(LOKASI / "model_retur.joblib")
    if list(pipa.classes_) != [0, 1]:
        raise ValueError("Kelas model tidak sesuai.")
    return pipa, info


def pilihan(pipa):
    """Isi daftar pilihan dari kategori yang dipelajari hanya di data latih."""
    enc = pipa.named_steps["olah"].named_transformers_["kat"].named_steps["kode"]
    opsi = {k: [str(v) for v in values if v != "__kosong__"]
            for k, values in zip(fr.KATEGORI, enc.categories_) if k in fr.MASUKAN}
    opsi["account_age_months"].sort(key=lambda v: -1 if v == "<1" else 21 if v == ">20" else int(v))
    opsi["order_value_band"].sort(key=lambda v: int(v.split("-")[0].rstrip("+")))
    return opsi


def prediksi(pipa, data):
    """Gunakan label predict asli dan ambil probabilitas berdasarkan indeks kelas."""
    if set(data) != set(fr.MASUKAN):
        raise ValueError("Isi tepat 15 fitur yang tersedia saat konfirmasi.")
    try:
        datetime.strptime(data["order_date"], "%m/%d/%Y")
    except (TypeError, ValueError):
        raise ValueError("Periksa tanggal pesanan.") from None
    for k, desc, wajib_positif in [
        ("product_weight_kg", "Berat produk harus positif.", True),
        ("locker_distance_km", "Jarak loker tidak boleh negatif.", False),
        ("promised_delivery_days", "Janji pengiriman harus bulat dan tidak negatif.", False),
    ]:
        x = data[k]
        if x is None:
            continue
        if not math.isfinite(x) or x < 0 or (wajib_positif and x == 0):
            raise ValueError(desc)
        if k == "promised_delivery_days":
            if not float(x).is_integer():
                raise ValueError(desc)
            if x == 0 and data["shipping_method"] != "same day":
                raise ValueError("Janji 0 hari hanya berlaku untuk Same Day. Ubah metode atau jumlah hari.")
    x = pd.DataFrame([data], columns=fr.MASUKAN)
    label = int(pipa.predict(x)[0])
    peluang = dict(zip(pipa.classes_.tolist(), map(float, pipa.predict_proba(x)[0])))
    return label, peluang
