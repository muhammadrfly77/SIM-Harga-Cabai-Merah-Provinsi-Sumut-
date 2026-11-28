# CabaiSumut — Dashboard Harga & Peluang Pasar Cabai Merah

Dashboard Streamlit untuk memantau harga cabai merah besar di lima kota Sumatera Utara:
Gunungsitoli, Medan, Padangsidimpuan, Pematangsiantar, dan Sibolga.

## Fitur
- KPI harga rata-rata, harga terbaru, tertinggi, dan terendah.
- Filter wilayah dan periode.
- Grafik perbandingan harga terbaru, tren mingguan, rata-rata bulanan, dan sebaran harga.
- Tabel statistik per wilayah.
- Analisis selisih harga sebagai indikasi peluang pasar.
- Simulasi selisih kotor setelah biaya angkut dan biaya lain.
- Tabel data dan unduh CSV.
- Sumber data lokal dari dokumen panduan, unggah CSV, atau koneksi database pusat Neon (opsional).

## Menjalankan di komputer
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy melalui GitHub dan Streamlit Community Cloud
1. Buat repository baru di GitHub, misalnya `dashboard-cabai-sumut`.
2. Unggah `app.py`, `requirements.txt`, `data_harga_cabai.csv`, dan `README.md`.
3. Buka https://share.streamlit.io/ lalu masuk dengan akun GitHub.
4. Pilih **Create app**, pilih repository, branch `main`, dan file utama `app.py`.
5. Klik **Deploy**. Aplikasi berjalan dengan data contoh tanpa konfigurasi tambahan.

## Menghubungkan database Neon (opsional)
Aplikasi membaca tabel pusat `harga_cabai_pusat`, sesuai alur sinkronisasi database pusat pada panduan.
Pastikan tabel pusat berisi kolom:
- `tanggal`
- `kabupaten_kota`
- `komoditas`
- `harga`
- `wilayah_sumber` (boleh NULL)
- `updated_at` (tidak wajib dibaca)

Di Streamlit Cloud, buka **App settings → Secrets** dan masukkan:
```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
```
Simpan secrets lalu reboot aplikasi. Jika `DATABASE_URL` belum tersedia, aplikasi otomatis memakai CSV contoh.
Jangan pernah menaruh password database di file Python atau repository GitHub.

## Catatan integrasi dengan panduan
Panduan menjelaskan lima database wilayah dan proses sinkronisasi ke tabel pusat `harga_cabai_pusat`.
Agar aplikasi dapat memakai database live, jalankan proses sinkronisasi di Google Colab terlebih dahulu.
Aplikasi ini membaca database pusat, bukan membuka lima koneksi database wilayah sekaligus.

## Struktur repository
```text
dashboard-cabai-sumut/
├── app.py
├── data_harga_cabai.csv
├── requirements.txt
├── README.md
└── .gitignore
```

## Keterangan data
Data contoh mengikuti baris INSERT pada dokumen panduan. Satuan harga adalah Rp/kg dan sumber dicatat sebagai PIHPS sebagaimana tertulis pada dokumen.

## Hal yang perlu disesuaikan pada notebook Google Colab di dokumen
Sebelum menjalankan sinkronisasi, periksa dua hal berikut:
1. Kode contoh mengambil data dari tabel `harga_cabai_sumut`, sedangkan bagian SQL awal membuat tabel per kota (`harga_gunungsitoli`, `harga_medan`, dan seterusnya). Samakan nama tabel pada query `ambil_data_cabai()` dengan nama tabel yang benar-benar dibuat di masing-masing database.
2. Bagian akhir memanggil variabel `db_pusat`, tetapi langkah input koneksi pada dokumen hanya meminta lima koneksi database wilayah. Tambahkan input koneksi database pusat, misalnya `db_pusat = getpass("Masukkan koneksi DB_PUSAT: ")`.
3. Jalankan `database_pusat.sql` pada database pusat sebelum sinkronisasi. Aplikasi Streamlit kemudian membaca tabel `harga_cabai_pusat`.

Tanpa database pusat, aplikasi tetap dapat dijalankan menggunakan CSV bawaan.
