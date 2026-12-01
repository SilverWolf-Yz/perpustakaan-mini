daftar_peminjaman = []
from datetime import datetime, timedelta

def pinjam_buku():

    kode = input("Kode Buku : ").strip().upper()

    buku = cari_kode_linear(kode)

    if buku is None:
        print("Buku tidak ditemukan.")
        return

    if buku["tersedia"] <= 0:
        print("Stok buku habis.")
        return

    nama_peminjam = input("Nama Peminjam : ").strip()

    if nama_peminjam == "":
        print("Nama peminjam tidak boleh kosong.")
        return

    tanggal_pinjam = datetime.now()
    tanggal_jatuh_tempo = tanggal_pinjam + timedelta(days=7)

    daftar_peminjaman.append({
        "kode": buku["kode"],
        "judul": buku["judul"],
        "peminjam": nama_peminjam,
        "tanggal_pinjam": tanggal_pinjam,
        "jatuh_tempo": tanggal_jatuh_tempo
    })

    buku["tersedia"] -= 1

    print("Peminjaman berhasil.")
    print(
        "Tanggal kembali maksimal:",
        tanggal_jatuh_tempo.strftime("%d/%m/%Y")
    )

def kembalikan_buku():

    kode = input(
        "Kode Buku yang dikembalikan : "
    ).strip().upper()

    ditemukan = None

    for data in daftar_peminjaman:
        if data["kode"] == kode:
            ditemukan = data
            break

    if ditemukan is None:
        print("Data peminjaman tidak ditemukan.")
        return

    buku = cari_kode_linear(kode)

    if buku:
        buku["tersedia"] += 1

    daftar_peminjaman.remove(ditemukan)

    print("Buku berhasil dikembalikan.")

def hitung_denda():

    kode = input(
        "Kode Buku : "
    ).strip().upper()

    peminjaman = None

    for data in daftar_peminjaman:
        if data["kode"] == kode:
            peminjaman = data
            break

    if peminjaman is None:
        print("Data peminjaman tidak ditemukan.")
        return

    try:
        tanggal_kembali = input(
            "Tanggal kembali (dd/mm/yyyy): "
        )

        tanggal_kembali = datetime.strptime(
            tanggal_kembali,
            "%d/%m/%Y"
        )

        jatuh_tempo = peminjaman["jatuh_tempo"]

        terlambat = (
            tanggal_kembali - jatuh_tempo
        ).days

        if terlambat <= 0:
            print("Tidak ada denda.")
        else:
            denda = terlambat * 2000

            print(
                f"Terlambat {terlambat} hari"
            )
            print(
                f"Denda = Rp{denda:,}"
            )

    except ValueError:
        print(
            "Format tanggal harus dd/mm/yyyy"
        )

def tampilkan_peminjaman():

    if not daftar_peminjaman:
        print("Tidak ada data peminjaman.")
        return

    print("\n=== DAFTAR PEMINJAMAN ===")

    for data in daftar_peminjaman:

        print(
            f"{data['kode']} | "
            f"{data['judul']} | "
            f"{data['peminjam']} | "
            f"Jatuh Tempo: "
            f"{data['jatuh_tempo'].strftime('%d/%m/%Y')}"
        )

    
