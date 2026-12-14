# Baca data dari file txt ke list (melewati baris rusak)

def muat_data(nama_file, jumlah_kolom):
    data = []
    try:
        with open(nama_file, "r", encoding="utf-8") as f:
            for no, baris in enumerate(f, start=1):
                baris = baris.strip()
                if not baris:
                    continue  # lewati baris kosong
                bagian = [x.strip() for x in baris.split("|")]
                if len(bagian) != jumlah_kolom:
                    print(f"Baris {no} dilewati (format salah).")
                    continue
                data.append(bagian)
    except FileNotFoundError:
        print(f"File {nama_file} belum ada, mulai dengan data kosong.")
    return data


# Tulis ulang list ke file txt
def simpan_data(nama_file, data):
    try:
        with open(nama_file, "w", encoding="utf-8") as f:
            for item in data:
                f.write("|".join(str(x) for x in item) + "\n")
        return True
    except OSError as e:
        print(f"Gagal simpan {nama_file}: {e}")
        return False


# Laporan ringkas
def laporan(buku, pinjam):
    total_buku = len(buku)
    # Anggap kolom ke-3 (indeks 2) adalah stok/jumlah kalau ada
    total_stok = sum(int(b[2]) for b in buku if len(b) > 2 and b[2].isdigit())
    print("\n--- Laporan Ringkas ---")
    print("Jumlah data buku      :", total_buku)
    print("Total stok (angka)    :", total_stok)
    print("Jumlah data peminjaman:", len(pinjam))

# menu nya~
def menu():
    buku = muat_data("data/buku.txt", 4)
    pinjam = muat_data("data/peminjaman.txt", 4)

    while True:
        print("\n--- Menu ---")
        print("1. Laporan Ringkas")
        print("2. Simpan Data")
        print("0. Keluar")
        pilih = input("Pilihan (1/2/0): ").strip()

        match pilih:
            case "1":
                laporan(buku, pinjam)
            case "2":
                if simpan_data("data/buku.txt", buku) and simpan_data("data/peminjaman.txt", pinjam):
                    print("Data tersimpan.")
            case "0":
                simpan_data("data/buku.txt", buku)
                simpan_data("data/peminjaman.txt", pinjam)
                print("Selesai.")
                break
            case _:
                print("Pilihan tidak valid.")