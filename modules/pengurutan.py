"""Fungsi pencarian dan pengurutan untuk katalog perpustakaan mini."""

from datetime import datetime
from difflib import SequenceMatcher
import re
import sys


DAFTAR_BUKU = [
    {
        "kode": "BK-001",
        "judul": "Belajar Python Dasar",
        "tahun": 2021,
        "rak": "Rak A1",
        "stok": "READY",
        "jumlah_eksemplar": 5,
    },
    {
        "kode": "BK-002",
        "judul": "Algoritma dan Pemrograman",
        "tahun": 2019,
        "rak": "Rak A2",
        "stok": "DIPINJAM",
        "jumlah_eksemplar": 2,
    },
    {
        "kode": "BK-003",
        "judul": "Panduan Python untuk Pemula",
        "tahun": 2023,
        "rak": "Rak B1",
        "stok": "READY",
        "jumlah_eksemplar": 3,
    },
    {
        "kode": "BK-004",
        "judul": "Cerita dari Nusantara",
        "tahun": 2018,
        "rak": "Rak A1",
        "stok": "READY",
        "jumlah_eksemplar": 4,
    },
    {
        "kode": "BK-005",
        "judul": "Dasar-Dasar Jaringan Komputer",
        "tahun": 2022,
        "rak": "Rak C1",
        "stok": "DIPINJAM",
        "jumlah_eksemplar": 1,
    },
]

DAFTAR_PEMINJAMAN = [
    {
        "kode_buku": "BK-001",
        "judul": "Belajar Python Dasar",
        "nama_peminjam": "Andi",
        "tanggal_pinjam": "05/01/2025",
    },
    {
        "kode_buku": "BK-003",
        "judul": "Panduan Python untuk Pemula",
        "nama_peminjam": "Bunga",
        "tanggal_pinjam": "18/02/2025",
    },
    {
        "kode_buku": "BK-002",
        "judul": "Algoritma dan Pemrograman",
        "nama_peminjam": "Citra",
        "tanggal_pinjam": "05/01/2024",
    },
]


def _kunci_alami(teks):
    """Kunci urut yang membaca angka sebagai angka (Rak A2 sebelum Rak A10)."""
    bagian = re.split(r"(\d+)", str(teks).casefold(), flags=re.ASCII)
    return [int(isi) if indeks % 2 else isi for indeks, isi in enumerate(bagian)]


def _cocok_kata_kunci(buku, kata_kunci):
    """Cek kata kunci pada kode, judul, tahun, dan lokasi rak."""
    kata_kunci = kata_kunci.strip().casefold()
    if not kata_kunci:
        return False

    kolom_pencarian = ("kode", "judul", "tahun", "rak")
    return any(
        kata_kunci in str(buku.get(kolom, "")).casefold()
        for kolom in kolom_pencarian
    )


def _sorot(teks, kata_kunci):
    """Beri tanda kurung siku pada bagian teks yang cocok."""
    teks = str(teks)
    kata_kunci = kata_kunci.strip()
    if not kata_kunci:
        return teks
    pola = re.compile(re.escape(kata_kunci), re.IGNORECASE)
    return pola.sub(lambda cocok: "[" + cocok.group(0) + "]", teks)


def cari_buku(daftar_buku, kata_kunci):
    """Cari buku berdasarkan kode, judul, tahun terbit, atau lokasi rak."""
    return [
        buku
        for buku in daftar_buku
        if _cocok_kata_kunci(buku, kata_kunci)
    ]


def cari_buku_di_rak(daftar_buku, lokasi_rak, kata_kunci):
    """Cari kata kunci hanya pada buku di lokasi rak yang dipilih."""
    lokasi_rak = lokasi_rak.strip().casefold()
    if not lokasi_rak:
        return []
    return [
        buku
        for buku in daftar_buku
        if lokasi_rak in str(buku.get("rak", "")).casefold()
        and _cocok_kata_kunci(buku, kata_kunci)
    ]


def cari_rentang_tahun(daftar_buku, tahun_awal, tahun_akhir):
    """Cari buku dengan tahun terbit di antara kedua batas, inklusif."""
    try:
        tahun_awal = int(tahun_awal)
        tahun_akhir = int(tahun_akhir)
    except (TypeError, ValueError):
        raise ValueError("Tahun harus berupa angka, misalnya 2020.") from None
    if tahun_awal > tahun_akhir:
        raise ValueError("Tahun awal tidak boleh lebih besar dari tahun akhir.")
    return [
        buku
        for buku in daftar_buku
        if tahun_awal <= int(buku["tahun"]) <= tahun_akhir
    ]


def _baca_periode(periode):
    """Validasi periode dan kembalikan jenis serta nilainya."""
    format_dikenal = (
        ("hari", r"\d{2}/\d{2}/\d{4}", "%d/%m/%Y"),
        ("bulan", r"\d{2}/\d{4}", "%m/%Y"),
        ("tahun", r"\d{4}", "%Y"),
    )
    for jenis, pola, format_waktu in format_dikenal:
        if re.fullmatch(pola, periode, flags=re.ASCII):
            try:
                return jenis, datetime.strptime(periode, format_waktu)
            except ValueError:
                raise ValueError(
                    "Periode '" + periode + "' bukan tanggal yang valid."
                ) from None
    raise ValueError("Format periode harus DD/MM/YYYY, MM/YYYY, atau YYYY.")


def filter_peminjaman_periode(daftar_peminjaman, periode):
    """Filter peminjaman berdasarkan tanggal, bulan, atau tahun peminjaman."""
    jenis, nilai = _baca_periode(periode.strip())
    hasil = []

    for peminjaman in daftar_peminjaman:
        try:
            tanggal = datetime.strptime(
                peminjaman["tanggal_pinjam"], "%d/%m/%Y"
            )
        except ValueError:
            raise ValueError(
                "Tanggal pinjam pada data "
                + str(peminjaman.get("kode_buku", "?"))
                + " tidak valid (harus DD/MM/YYYY)."
            ) from None

        if jenis == "hari":
            cocok = tanggal.date() == nilai.date()
        elif jenis == "bulan":
            cocok = (tanggal.year, tanggal.month) == (nilai.year, nilai.month)
        else:
            cocok = tanggal.year == nilai.year

        if cocok:
            hasil.append(peminjaman)
    return hasil


def saran_judul_mirip(daftar_buku, kata_kunci, batas=3):
    """Berikan judul yang mungkin dimaksud untuk kata kunci yang salah ketik."""
    kata_dicari = re.findall(r"\w+", kata_kunci.casefold())
    if not kata_dicari:
        return []

    kandidat = []
    for buku in daftar_buku:
        judul = str(buku["judul"])
        kata_judul = re.findall(r"\w+", judul.casefold())
        # default=0 mencegah error jika judul tidak punya satu pun kata.
        kemiripan = max(
            (
                SequenceMatcher(None, dicari, kata).ratio()
                for dicari in kata_dicari
                for kata in kata_judul
            ),
            default=0,
        )
        if kemiripan >= 0.6:
            kandidat.append((kemiripan, judul))

    kandidat.sort(key=lambda item: (-item[0], item[1].casefold()))
    return [judul for _, judul in kandidat[:batas]]


def cari_buku_dengan_saran(daftar_buku, kata_kunci):
    """Kembalikan hasil pencarian dan saran judul jika tidak ada hasil."""
    hasil = cari_buku(daftar_buku, kata_kunci)
    saran = [] if hasil else saran_judul_mirip(daftar_buku, kata_kunci)
    return hasil, saran


def urut_judul_az(daftar_buku):
    """Urutkan judul dari A sampai Z (angka dibaca sebagai angka)."""
    return sorted(daftar_buku, key=lambda buku: _kunci_alami(buku["judul"]))


def urut_tahun_terbaru(daftar_buku):
    """Urutkan tahun terbit dari yang terbaru."""
    return sorted(daftar_buku, key=lambda buku: int(buku["tahun"]), reverse=True)


def urut_jumlah_eksemplar(daftar_buku):
    """Urutkan jumlah eksemplar dari yang terbanyak."""
    return sorted(
        daftar_buku,
        key=lambda buku: int(buku["jumlah_eksemplar"]),
        reverse=True,
    )


def urut_gabungan(daftar_buku):
    """Urutkan rak A-Z, READY lebih dulu, tahun terbaru, lalu judul A-Z."""
    return sorted(
        daftar_buku,
        key=lambda buku: (
            _kunci_alami(buku["rak"]),
            0 if str(buku["stok"]).upper() == "READY" else 1,
            -int(buku["tahun"]),
            _kunci_alami(buku["judul"]),
        ),
    )


def tampilkan_buku(daftar_buku, kata_kunci=""):
    """Tampilkan daftar buku; kata kunci yang cocok diberi tanda [ ]."""
    if not daftar_buku:
        print("Tidak ada buku yang ditemukan.")
        return

    for buku in daftar_buku:
        print(
            "- {kode} | {judul} | {tahun} | {rak} | "
            "Stok: {stok} | Eksemplar: {jumlah}".format(
                kode=_sorot(buku["kode"], kata_kunci),
                judul=_sorot(buku["judul"], kata_kunci),
                tahun=_sorot(buku["tahun"], kata_kunci),
                rak=_sorot(buku["rak"], kata_kunci),
                stok=buku["stok"],
                jumlah=buku["jumlah_eksemplar"],
            )
        )


def tampilkan_peminjaman(daftar_peminjaman):
    """Tampilkan daftar peminjaman."""
    if not daftar_peminjaman:
        print("Tidak ada peminjaman pada periode tersebut.")
        return

    for peminjaman in daftar_peminjaman:
        print(
            "- {tanggal} | {kode} | {judul} | Peminjam: {nama}".format(
                tanggal=peminjaman["tanggal_pinjam"],
                kode=peminjaman["kode_buku"],
                judul=peminjaman["judul"],
                nama=peminjaman["nama_peminjam"],
            )
        )


def menu_interaktif(daftar_buku, daftar_peminjaman):
    """Tampilkan menu pencarian dan pengurutan untuk penggunaan interaktif."""
    while True:
        print(
            "\n=== MENU PENCARIAN & PENGURUTAN ===\n"
            "1. Cari buku serbaguna\n"
            "2. Cari buku berdasarkan rak dan kata kunci\n"
            "3. Cari buku berdasarkan rentang tahun\n"
            "4. Filter peminjaman berdasarkan periode\n"
            "5. Urutkan judul A-Z\n"
            "6. Urutkan tahun terbaru\n"
            "7. Urutkan jumlah eksemplar terbanyak\n"
            "8. Urutkan gabungan\n"
            "0. Keluar"
        )
        pilihan = input("Pilih menu: ").strip()

        try:
            if pilihan == "1":
                kata_kunci = input("Masukkan kata kunci: ")
                hasil, saran = cari_buku_dengan_saran(
                    daftar_buku, kata_kunci
                )
                tampilkan_buku(hasil, kata_kunci)
                if saran:
                    print("Mungkin yang Anda maksud: " + ", ".join(saran))
            elif pilihan == "2":
                rak = input("Masukkan lokasi rak, misalnya Rak A: ")
                kata_kunci = input("Masukkan kata kunci: ")
                tampilkan_buku(
                    cari_buku_di_rak(daftar_buku, rak, kata_kunci),
                    kata_kunci,
                )
            elif pilihan == "3":
                awal = input("Masukkan tahun awal: ")
                akhir = input("Masukkan tahun akhir: ")
                tampilkan_buku(cari_rentang_tahun(daftar_buku, awal, akhir))
            elif pilihan == "4":
                periode = input("Masukkan periode (DD/MM/YYYY, MM/YYYY, YYYY): ")
                tampilkan_peminjaman(
                    filter_peminjaman_periode(daftar_peminjaman, periode)
                )
            elif pilihan == "5":
                tampilkan_buku(urut_judul_az(daftar_buku))
            elif pilihan == "6":
                tampilkan_buku(urut_tahun_terbaru(daftar_buku))
            elif pilihan == "7":
                tampilkan_buku(urut_jumlah_eksemplar(daftar_buku))
            elif pilihan == "8":
                tampilkan_buku(urut_gabungan(daftar_buku))
            elif pilihan == "0":
                print("Menu selesai.")
                break
            else:
                print("Pilihan tidak tersedia. Silakan pilih lagi.")
        except ValueError as kesalahan:
            print("Input tidak valid: " + str(kesalahan))


def jalankan_demo():
    """Jalankan contoh semua fitur dengan data yang tersedia di file ini."""
    print("=== DEMO PENCARIAN BUKU SERBAGUNA ===")
    for kata_kunci in ("Python", "BK-003", "2021", "A1"):
        print("\nKata kunci:", kata_kunci)
        tampilkan_buku(cari_buku(DAFTAR_BUKU, kata_kunci), kata_kunci)

    print("\n=== DEMO PENCARIAN BERDASARKAN RAK + KATA KUNCI ===")
    tampilkan_buku(
        cari_buku_di_rak(DAFTAR_BUKU, "Rak A", "Python"), "Python"
    )

    print("\n=== DEMO PENCARIAN RENTANG TAHUN (2019-2022) ===")
    tampilkan_buku(cari_rentang_tahun(DAFTAR_BUKU, 2019, 2022))

    print("\n=== DEMO FILTER PEMINJAMAN BERDASARKAN PERIODE ===")
    for periode in ("05/01/2025", "02/2025", "2024"):
        print("\nPeriode:", periode)
        tampilkan_peminjaman(
            filter_peminjaman_periode(DAFTAR_PEMINJAMAN, periode)
        )

    print("\n=== DEMO SARAN JUDUL UNTUK SALAH KETIK ===")
    kata_kunci = "Pythn"
    hasil, saran = cari_buku_dengan_saran(DAFTAR_BUKU, kata_kunci)
    tampilkan_buku(hasil, kata_kunci)
    if saran:
        print("Mungkin yang Anda maksud: " + ", ".join(saran))

    fitur_pengurutan = (
        ("Judul A-Z", urut_judul_az),
        ("Tahun terbaru ke terlama", urut_tahun_terbaru),
        ("Jumlah eksemplar terbanyak", urut_jumlah_eksemplar),
        ("Gabungan", urut_gabungan),
    )
    for nama, fungsi_urut in fitur_pengurutan:
        print("\n=== DEMO PENGURUTAN: " + nama + " ===")
        tampilkan_buku(fungsi_urut(DAFTAR_BUKU))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--menu":
        try:
            menu_interaktif(DAFTAR_BUKU, DAFTAR_PEMINJAMAN)
        except (EOFError, KeyboardInterrupt):
            print("\nMenu dihentikan.")
    else:
        jalankan_demo()
