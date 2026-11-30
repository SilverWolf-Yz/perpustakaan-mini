def cari_kode_linear(kode):
    for b in daftar_buku:
        if b["kode"].lower() == kode.lower():
            return b
    return None


def tambah_buku():
    kode = input("Kode buku       : ").strip().upper()
    if kode == "":
        print("  ! Kode tidak boleh kosong.")
        return
    jumlah = input_angka("Jumlah eksemplar tambahan/baru: ", 1)

    buku = cari_kode_linear(kode)
    if buku:
        buku["total"] += jumlah
        buku["tersedia"] += jumlah
        print(f"  Stok '{buku['judul']}' ditambah. Total sekarang {buku['total']}.")
    else:
        judul = input("Judul           : ").strip()
        penulis = input("Penulis         : ").strip()
        if judul == "":
            print("  ! Judul tidak boleh kosong.")
            return
        tahun = input_angka("Tahun terbit     : ", 1)
        daftar_buku.append({"kode": kode, "judul": judul, "penulis": penulis,
                            "tahun": tahun, "total": jumlah,
                            "tersedia": jumlah})
        print("  Buku baru ditambahkan.")
    simpan_data()


def status_ketersediaan(buku):
    return "Tersedia" if buku["tersedia"] > 0 else "Dipinjam semua"


def tampilkan_katalog(data=None):
    data = daftar_buku if data is None else data
    if not data:
        print("\n(Katalog kosong)")
        return
    print(f"\n{'Kode':<8}{'Judul':<30}{'Penulis':<20}{'Tahun':<7}"
          f"{'Stok':<8}Status")
    print("-" * 90)
    for b in data:
        stok = f"{b['tersedia']}/{b['total']}"
        print(f"{b['kode']:<8}{b['judul'][:28]:<30}{b['penulis'][:18]:<20}"
              f"{b['tahun']:<7}{stok:<8}{status_ketersediaan(b)}")
