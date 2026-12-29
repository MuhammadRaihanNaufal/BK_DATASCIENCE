# Sel 76 | Membuat form 15 fitur, tombol prediksi dan visualisasi
"""Jalankan dengan python -m streamlit run app.py dari folder aplikasi."""
from datetime import datetime
from html import escape

import streamlit as st

from prediksi import CONTOH, LOKASI, muat, pilihan, prediksi

st.set_page_config(page_title="Prediksi pengajuan retur · UDINUS", page_icon="📦", layout="wide")
st.html(LOKASI / "tampilan.css")


@st.cache_resource(show_spinner="Memuat pipeline…")
def sumber():
    return muat()


def angka(x, d=0):
    return f"{x:,.{d}f}".translate(str.maketrans(",.", ".,"))


def persen(x):
    return angka(100 * x, 2) + "%"


try:
    model, info = sumber()
    daftar = pilihan(model)
except Exception as exc:
    st.error("Pipeline gagal dimuat. Gunakan satu paket lengkap dan pasang requirements.txt.")
    if isinstance(exc, ValueError):
        st.caption(str(exc))
    st.stop()

NAMA = {
    "order_date": "Tanggal pesanan", "product_category": "Kategori produk",
    "order_value_band": "Rentang nilai pesanan", "product_weight_kg": "Berat produk (kg)",
    "package_size": "Ukuran paket", "product_certification": "Sertifikasi produk",
    "customer_city": "Kota pelanggan", "customer_segment": "Segmen pelanggan",
    "account_age_months": "Usia akun", "order_priority": "Prioritas",
    "payment_method": "Pembayaran", "preferred_contact_channel": "Kanal kontak",
    "shipping_method": "Metode pengiriman", "promised_delivery_days": "Janji kirim (hari)",
    "locker_distance_km": "Jarak loker (km)",
}
BANTU = {
    "account_age_months": "Usia akun saat konfirmasi. Pilih kategori khusus untuk kurang dari 1 atau lebih dari 20 bulan.",
    "order_date": "Pipeline mengambil bulan dan hari dalam minggu dari tanggal ini.",
    "order_value_band": "Pilih rentang nominal sesuai kategori pada data sumber, tanpa konversi mata uang.",
    "product_certification": "Pilih Tidak tercatat jika sertifikasi tidak tersedia.",
    "promised_delivery_days": "Durasi yang dijanjikan saat konfirmasi. Nol hari hanya berlaku untuk Same Day.",
    "locker_distance_km": "Jarak ke loker terdekat. Kosongkan jika tidak diketahui.",
    "order_priority": "Prioritas saat pesanan dibuat, sebelum pengiriman.",
}
SINGKAT = {"sms": "SMS", "paypal": "PayPal", "fcc": "FCC", "ce mark": "CE Mark",
           "oeko-tex": "OEKO-TEX", "rohs": "RoHS", "gmp": "GMP", "haccp": "HACCP",
           "iso 9001": "ISO 9001", "iso 14001": "ISO 14001", "iso 22000": "ISO 22000",
           "usda organic": "USDA Organic", "fsc": "FSC", "ul listed": "UL Listed"}


def teks(k, v):
    if v is None or v == "":
        return "Tidak tercatat"
    if k == "account_age_months":
        return {"<1": "Kurang dari 1 bulan", ">20": "Lebih dari 20 bulan"}.get(v, v + " bulan")
    if k == "order_date":
        return datetime.strptime(v, "%m/%d/%Y").strftime("%d/%m/%Y")
    if k == "order_value_band":
        return v.replace("-", "–")
    if isinstance(v, (float, int)):
        return angka(v, 0 if k == "promised_delivery_days" else 2)
    return SINGKAT.get(v, v.title())


def isi_contoh(kode):
    baris = CONTOH[kode].copy()
    for k, v in baris.items():
        if k == "order_date":
            v = datetime.strptime(v, "%m/%d/%Y").date()
        elif k in daftar and v is None:
            v = ""
        st.session_state[k] = v
    st.session_state.terakhir = (f"Contoh {kode}", baris, *prediksi(model, baris))


def masukan(k):
    label = NAMA[k]
    kw = {"key": k, "help": BANTU.get(k)}
    if k == "order_date":
        tgl = st.date_input(label, value=None, format="DD/MM/YYYY", **kw)
        return tgl.strftime("%m/%d/%Y") if tgl else None
    if k in daftar:
        v = st.selectbox(label, [*daftar[k], ""], index=None,
                         format_func=lambda x: teks(k, x), placeholder="Pilih kategori", **kw)
        return v or None
    if k == "promised_delivery_days":
        return st.number_input(label, min_value=0, value=None, step=1, placeholder="Belum tersedia", **kw)
    return st.number_input(label, min_value=0.01 if k == "product_weight_kg" else 0.0,
                           value=None, step=0.1, format="%.2f", placeholder="Belum tersedia", **kw)


def baris_form(*daftar_kunci):
    for kolom, k in zip(st.columns(len(daftar_kunci)), daftar_kunci):
        with kolom:
            data[k] = masukan(k)


def tampil_hasil(judul, x, label, prob):
    status = "Diajukan retur" if label else "Tidak diajukan retur"
    p = prob[1]
    st.html(f"""
        <div class="kartu">
          <div class="kecil">Hasil prediksi &nbsp; / &nbsp; {escape(judul)}</div>
          <div class="peluang">
            <div class="cincin" style="background:conic-gradient(#63dcc7 {100*p:.5f}%,#446477 0)"
                 aria-label="Probabilitas model untuk retur {persen(p)}">
              <div class="angka">{persen(p)}</div>
            </div>
            <div><p class="kelas">Prediksi kelas {label}</p><h2>{status}</h2></div>
          </div>
          <div class="legend"><span style="--warna:#63dcc7">Pengajuan retur</span><b>{persen(p)}</b></div>
          <div class="legend"><span style="--warna:#84a1b3">Tanpa pengajuan</span><b>{persen(prob[0])}</b></div>
          <p class="detail">Probabilitas dari model berbobot kelas ini belum dikalibrasi.
          Gunakan sebagai skor untuk demonstrasi.</p>
        </div>""")
    with st.expander("Lihat masukan yang diprediksi"):
        st.caption("Perubahan pada formulir baru dihitung setelah tombol prediksi ditekan.")
        for k in NAMA:
            st.text(f"{NAMA[k]} · {teks(k, x[k])}")


def tampil_faktor():
    utama = info["pengaruh"][:3]
    acuan = max(utama[0]["turun_ap"], 1e-9)
    batang = ""
    for item in utama:
        nilai = item["turun_ap"]
        batang += f"""
           <div class="row"><span>{escape(item["nama"])}</span><b>{angka(nilai, 2)}</b></div>
           <div class="rel"><i style="width:{max(0, 100*nilai/acuan):.3f}%"></i></div>"""
    st.html(f"""
        <div class="faktor">
          <h2>Fitur utama model</h2>
          <p>Penurunan <i>average precision</i> saat fitur diacak, dalam poin persentase.</p>
          {batang}
          <p class="akhir">Hasil ini merangkum seluruh data uji. Nilai yang lebih besar menunjukkan
          peran lebih kuat dalam mengurutkan risiko secara keseluruhan.</p>
        </div>""")


if "terakhir" not in st.session_state:
    isi_contoh("A")
judul, tombol = st.columns([2.1, 1], vertical_alignment="bottom")
with judul:
    st.html("""
        <div class="kepala">
          <div class="merek">
          UDINUS &nbsp; / &nbsp; Data Science</div>
          <h1>Prediksi pengajuan retur</h1>
          <p>Gunakan informasi saat pesanan dikonfirmasi. Ubah isian, lalu tekan Prediksi retur.</p>
        </div>""")
with tombol:
    with st.container(horizontal=True, horizontal_alignment="right"):
        for kode in ("A", "B"):
            st.button(f"Contoh {kode}", key="contoh_" + kode, on_click=isi_contoh,
                      args=(kode,), help="Muat pesanan buatan dan hitung prediksinya.")

kiri, kanan = st.columns([1.78, 1], gap="medium")
with kiri:
    data = {}
    with st.form("pesanan", enter_to_submit=False):
        st.html('<div class="bagian"><span>01</span> Pesanan dan produk</div>')
        baris_form("order_date", "product_category", "order_value_band")
        baris_form("product_weight_kg", "package_size", "product_certification")
        st.html('<div class="bagian sub"><span>02</span> Pelanggan</div>')
        baris_form("customer_city", "customer_segment", "account_age_months")
        st.html('<div class="bagian sub"><span>03</span> Pembayaran dan pengiriman</div>')
        baris_form("payment_method", "preferred_contact_channel", "order_priority")
        baris_form("shipping_method", "promised_delivery_days", "locker_distance_km")
        proses = st.form_submit_button("Prediksi retur", key="hitung", type="primary", width="stretch")
    if proses:
        try:
            st.session_state.terakhir = ("Formulir", data.copy(), *prediksi(model, data))
        except ValueError as masalah:
            st.session_state.terakhir = None
            st.error(str(masalah))

with kanan:
    if st.session_state.terakhir is not None:
        tampil_hasil(*st.session_state.terakhir)
    else:
        st.info("Perbaiki masukan lalu tekan Prediksi retur kembali.")
    tampil_faktor()
    with st.expander("Kinerja dan batas penggunaan"):
        cm, skor = info["cm"], info["metrik"]
        st.markdown(f"**{info['model']} hasil tuning** · F1 validasi {persen(info['f1_cv'])}.")
        st.write(f"Pada {angka(info['n_uji'])} pesanan uji, recall mencapai {persen(skor['Recall'])}, "
                 f"precision {persen(skor['Precision'])}, F1 {persen(skor['F1'])} "
                 f"dan accuracy {persen(skor['Accuracy'])}.")
        st.write(f"Model menandai {angka(cm['TP'] + cm['FP'])} pesanan. "
                 f"Ada {angka(cm['FP'])} peringatan palsu dan {angka(cm['FN'])} pengajuan terlewat.")
        st.write(f"Aturan selalu menandai retur menghasilkan F1 {persen(info['f1_acuan'])}. "
                 "Keunggulan model belum meyakinkan. Jangan gunakan hasil untuk menolak pesanan.")
        st.caption("Grafik mengukur pengaruh fitur terhadap urutan skor kelompok, tanpa membuktikan sebab retur individu.")

st.html('<div class="bawah">Demonstrasi akademik &nbsp; · &nbsp; Random Forest &nbsp; · &nbsp; '
        'Pengajuan retur tidak selalu berakhir dengan pengembalian barang.</div>')
