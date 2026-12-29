# Sel 80 | Membuat pengujian model serta interaksi formulir Streamlit
"""Uji cepat dengan python uji_aplikasi.py dari direktori aplikasi."""
from math import isclose
import pandas as pd
from prediksi import CONTOH, LOKASI, muat, pilihan, prediksi
from fitur_retur import MASUKAN


def uji_model():
    model, info = muat()
    kategori = pilihan(model)
    for id_contoh, x in CONTOH.items():
        assert all(x[k] is None or x[k] in opsi for k, opsi in kategori.items())
        kelas, skor = prediksi(model, x)
        asli = pd.DataFrame([x], columns=MASUKAN)
        assert kelas == int(model.predict(asli)[0])
        assert isclose(skor[1], model.predict_proba(asli)[0, 1], abs_tol=1e-12)
        assert isclose(sum(skor.values()), 1, abs_tol=1e-12)
        assert kelas == {"A": 1, "B": 0}[id_contoh]
        print(f"Contoh {id_contoh} · kelas {kelas} · skor kelas 1 {skor[1]:.6f}")
    kosong = dict(CONTOH["A"], product_weight_kg=None, customer_city="kota baru",
                  locker_distance_km=None, product_certification=None)
    assert prediksi(model, kosong)[0] in [0, 1]
    for edit in ({"product_weight_kg": 0}, {"locker_distance_km": -1},
                 {"promised_delivery_days": 0}, {"order_date": "02/30/2026"},
                 {"return_reason": "bocor"}, {"return_requested": 1}):
        try:
            prediksi(model, dict(CONTOH["A"], **edit))
        except ValueError:
            continue
        raise AssertionError(f"Masukan tidak sah lolos {list(edit)}")
    assert sum(info["cm"].values()) == info["n_uji"]
    print("Lulus pemeriksaan model, masukan kosong, kategori baru dan validasi input.")


def uji_form():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(LOKASI / "app.py"), default_timeout=35).run()
    assert not app.exception and not app.error
    assert len(app.selectbox) + len(app.number_input) + len(app.date_input) == len(MASUKAN)
    assert app.session_state["terakhir"][2] == 1
    app.button(key="contoh_B").click().run()
    assert app.session_state["terakhir"][2] == 0
    app.button(key="hitung").click().run()
    assert app.session_state["terakhir"][0:2] == ("Formulir", CONTOH["B"])
    app.button(key="contoh_A").click().run()
    app.number_input(key="promised_delivery_days").set_value(0)
    app.button(key="hitung").click().run()
    assert app.error and app.session_state["terakhir"] is None
    app.number_input(key="promised_delivery_days").set_value(7)
    app.button(key="hitung").click().run()
    assert not app.error and not app.exception
    hasil = app.session_state["terakhir"]
    assert hasil[1] == dict(CONTOH["A"], promised_delivery_days=7)
    assert hasil[2:] == prediksi(muat()[0], hasil[1])
    print("Lulus pengujian form, kedua contoh, penolakan nilai keliru dan hitung ulang.")


if __name__ == "__main__":
    uji_model()
    uji_form()
