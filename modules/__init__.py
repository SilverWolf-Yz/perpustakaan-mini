"""Perpustakaan mini: katalog, pencarian, pengurutan, dan peminjaman.

Contoh pemakaian dari luar package:

    import perpustakaan_mini as pm

    pm.muat_data()
    hasil, saran = pm.cari_buku_dengan_saran(pm.daftar_buku, "python")
    pm.tampilkan_buku(hasil, "python")
"""

from .perpustakaan import (
    # data bersama (list yang sama, diubah di tempat)
    daftar_buku,
    daftar_peminjaman,
    # penyimpanan & input
    muat_data,
    simpan_data,
    input_angka,
    # katalog
    cari_kode_linear,
    tambah_buku,
    status_ketersediaan,
    tampilkan_buku,
    tampilkan_katalog,
    # pencarian
    cari_buku,
    cari_buku_di_rak,
    cari_rentang_tahun,
    cari_buku_dengan_saran,
    saran_judul_mirip,
    # pengurutan
    urut_judul_az,
    urut_tahun_terbaru,
    urut_jumlah_eksemplar,
    urut_gabungan,
    # peminjaman
    filter_peminjaman_periode,
    tampilkan_peminjaman,
    pinjam_buku,
    kembalikan_buku,
    # menu
    menu_utama,
    jalankan_demo,
)

__version__ = "1.0.0"

__all__ = [
    "daftar_buku", "daftar_peminjaman",
    "muat_data", "simpan_data", "input_angka",
    "cari_kode_linear", "tambah_buku", "status_ketersediaan",
    "tampilkan_buku", "tampilkan_katalog",
    "cari_buku", "cari_buku_di_rak", "cari_rentang_tahun",
    "cari_buku_dengan_saran", "saran_judul_mirip",
    "urut_judul_az", "urut_tahun_terbaru",
    "urut_jumlah_eksemplar", "urut_gabungan",
    "filter_peminjaman_periode", "tampilkan_peminjaman",
    "pinjam_buku", "kembalikan_buku",
    "menu_utama", "jalankan_demo",
]
