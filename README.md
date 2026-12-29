# Prediksi pengajuan retur pesanan

Demonstrasi akademik Bimbingan Karir Data Science, Universitas Dian Nuswantoro. Masukan terdiri atas 15 fitur yang tersedia ketika pesanan dikonfirmasi. Kelas 1 berarti ada pengajuan retur. Pipeline Random Forest menggunakan bobot kelas. Probabilitas model belum dikalibrasi. Jangan menjadikan skor sebagai dasar otomatis penolakan pesanan.

## 1. Siapkan folder

Ekstrak ZIP. Buka terminal di folder yang langsung berisi app.py. CSV, notebook, internet untuk prediksi, dan akun pelanggan tidak diperlukan. Gunakan hanya model joblib dari sumber tepercaya. Pemuatan berkas model asing dapat menjalankan kode. Pemeriksaan sidik hanya mendeteksi ketidakcocokan berkas.

- app.py dan tampilan.css menyediakan tampilan.
- prediksi.py memeriksa masukan, memuat model, dan menyediakan dua pesanan buatan.
- model_retur.joblib dan fitur_retur.py memuat pipeline beserta logika pembersihannya.
- ringkasan.json berisi hasil evaluasi agregat, versi dan sidik berkas. Tidak ada baris transaksi.
- requirements.txt mengunci dependensi utama. Versi Python mengikuti nilai python di ringkasan.json.
- .streamlit/config.toml mengatur tema. .gitignore dan .gitattributes membantu menjaga isi repositori.
- uji_aplikasi.py menguji pipeline serta interaksi form.

## 2. Jalankan secara lokal

Paket distribusi telah diuji pada Python 3.12. Jika mengekspor kembali dari Colab, cocokkan versi Python dengan Sel 72 dan gunakan semua berkas dari ekspor yang sama. Jalankan perintah sesuai sistem operasi. Aktivasi lingkungan virtual tidak diperlukan.

### Windows PowerShell

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m pip check
    .\.venv\Scripts\python.exe uji_aplikasi.py
    .\.venv\Scripts\python.exe -m streamlit run app.py

### macOS atau Linux

    python3.12 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python -m pip check
    .venv/bin/python uji_aplikasi.py
    .venv/bin/python -m streamlit run app.py

Buka alamat Local URL yang muncul di terminal, umumnya http://localhost:8501. Pilih Contoh A dan tekan **Prediksi retur**, kemudian ulangi dengan Contoh B. Lihat skor di keluaran uji_aplikasi.py sebagai pembanding. Ubah janji pengiriman Contoh A menjadi 0 hari. Dengan metode International, aplikasi harus meminta perbaikan. Ubah menjadi 7 lalu tekan tombol lagi. Hentikan server dengan Ctrl+C.

## 3. Unggah ke GitHub

1. Masuk ke [GitHub](https://github.com/new). Buat repositori kosong, misalnya prediksi-retur-udinus. Jangan tambahkan README otomatis. Pilih Private jika izin distribusi kode atau berkas model belum jelas. Streamlit dapat memerlukan akses ke repositori privat.
2. Gunakan Git dari folder aplikasi agar berkas tersembunyi dan berkas biner ikut terkirim. Ganti NAMA_AKUN dan nama repositori sesuai akun. Saat diminta, masuk lewat autentikasi GitHub. Jangan simpan kredensial di proyek.
3. Jalankan perintah di bawah. Sebelum commit, periksa hasil git status. Hanya berkas yang terdaftar di bawah boleh ikut. Hindari data mentah, keluaran notebook, lingkungan virtual dan kredensial.

    git init
    git branch -M main
    git add -- app.py prediksi.py fitur_retur.py model_retur.joblib ringkasan.json tampilan.css requirements.txt uji_aplikasi.py README.md .streamlit/config.toml .gitignore .gitattributes
    git status --short
    git commit -m "Siapkan demonstrasi prediksi pengajuan retur"
    git remote add origin https://github.com/NAMA_AKUN/prediksi-retur-udinus.git
    git push -u origin main

4. Periksa cabang main di GitHub. app.py dan requirements.txt harus berada di tingkat paling atas. Jangan hanya mengunggah ZIP. Alternatif tanpa terminal Git adalah membuka GitHub Desktop, menambahkan repositori lokal hasil git init, lalu memakai Commit dan Publish repository setelah memeriksa isinya.

## 4. Deploy ke Streamlit Community Cloud

1. Buka [share.streamlit.io](https://share.streamlit.io/), masuk dan hubungkan GitHub. Berikan akses yang diperlukan ke repositori aplikasi.
2. Pilih **Create app** lalu **Yup, I have an app**. Pilih repositori, cabang main dan path app.py. Jika tidak tampil, masukkan alamat GitHub untuk app.py lewat Paste GitHub URL.
3. Buka **Advanced settings**, pilih Python 3.12 untuk paket ini atau ikuti versi dari Sel 72 jika ekspor ulang. Aplikasi ini tidak memerlukan secrets. Simpan dan klik **Deploy**.
4. Periksa log sampai aplikasi terbuka. Di Settings lalu Sharing, atur Who can view this app ke **This app is public and searchable** bila publikasi diizinkan. Alternatifnya, buka Share dan pilih **Make this app public**. Pastikan yang dibagikan adalah URL aplikasi berakhiran .streamlit.app.

## 5. Verifikasi publik

Buka URL dari jendela privat tanpa masuk. Pastikan formulir muncul tanpa halaman permintaan akses. Jalankan kedua contoh, ubah satu masukan dan hitung ulang. Periksa tampilan di ponsel. Salin URL yang sudah diuji, lalu ulangi pemeriksaan menjelang presentasi. Tautan localhost dan halaman pengelolaan tidak dapat dipakai sebagai bukti akses publik.

Jika terjadi kesalahan, buka Manage app dan periksa log. Untuk masalah import, pastikan seluruh berkas ada dalam satu direktori dengan kapitalisasi yang benar. Untuk perbedaan versi, pasang requirements.txt dan gunakan berkas model bersama ringkasan.json dan fitur_retur.py dari ekspor yang sama. Untuk perbedaan versi Python di Cloud, buat deployment baru dengan versi yang sesuai. Hindari mengedit model atau sidik secara manual.

[Dokumentasi deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [Pengaturan akses](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)
