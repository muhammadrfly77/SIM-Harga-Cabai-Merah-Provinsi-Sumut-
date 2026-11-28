-- Jalankan pada database Neon pusat sebelum sinkronisasi dari Google Colab.
CREATE TABLE IF NOT EXISTS harga_cabai_pusat (
    id BIGSERIAL PRIMARY KEY,
    tanggal DATE NOT NULL,
    kabupaten_kota VARCHAR(100) NOT NULL,
    komoditas VARCHAR(100) NOT NULL,
    harga BIGINT NOT NULL,
    wilayah_sumber VARCHAR(100),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (tanggal, kabupaten_kota)
);
