from pprint import pprint


def baca_buku():
    # bikin tempat penyimpanan sementaranya dulu
    daftar_buku = []
    try:
        # [1] membaca
        with open("data/buku.txt", "r") as file:
            for baris in file:
                baris = baris.strip()

                # [2] Merapikan
                if baris == "":                             # kalau ada spasi kanan / kiri bakal di hapus
                    continue

                bagian = baris.split("|")                   # membagi berdasarkan |
                if len(bagian) != 6:
                    print("Format baris salah, dilewati.")
                    continue

                # Cek stok harus angka
                try:
                    angka = int(bagian[4])
                except ValueError:
                    print("Error: stok bukan angka.")
                    continue

                # rapikan format buku
                format_buku = {
                    "Kode": bagian[0],
                    "Nama Buku": bagian[1],
                    "Penerbit": bagian[2],
                    "Dibuat Tahun": bagian[3],
                    "Stok": angka,
                    "Status": bagian[5],
                }
                # masukan format buku ke daftar buku (biar rapi)
                daftar_buku.append(format_buku)

    # Kalau file txt ga ada = error
    except FileNotFoundError:
        print("Error: File buku tidak ditemukan!")

    return daftar_buku






BATAS_HARI = 7          # batas waktu pinjam sebelum kena denda
DENDA_PER_HARI = 2000   # tarif denda per hari keterlambatan


def simpan_buku(daftar_buku, nama_file="data/buku.txt"):
    try:
        # [1] membuka file mode 'w' untuk menimpa isi lama dengan data terbaru
        with open(nama_file, "w") as file:
            for buku in daftar_buku:
                # urutan kolom harus sama persis dengan baca_buku()
                baris = (
                    f"{buku['Kode']}|"
                    f"{buku['Nama Buku']}|"
                    f"{buku['Penerbit']}|"
                    f"{buku['Dibuat Tahun']}|"
                    f"{buku['Stok']}|"
                    f"{buku['Status']}\n"
                )
                file.write(baris)
        print("Data buku berhasil disimpan.")
        return True
    except (OSError, PermissionError):
        print("Error: Gagal menyimpan file buku.")
        return False
    except KeyError:
        print("Error: Ada data buku yang format key-nya tidak sesuai.")
        return False


def baca_peminjaman(nama_file="data/peminjaman.txt"):
    daftar_pinjam = []
    try:
        with open(nama_file, "r") as file:
            for baris in file:
                baris = baris.strip()

                if baris == "":
                    continue

                bagian = baris.split("|")
                if len(bagian) != 4:
                    print("Format baris peminjaman salah, dilewati.")
                    continue

                # cek lama hari harus angka pakai try-except
                try:
                    lama_hari = int(bagian[2])
                except ValueError:
                    print("Error: lama hari bukan angka, dilewati.")
                    continue

                data_pinjam = {
                    "Kode Buku": bagian[0],
                    "Peminjam": bagian[1],
                    "Lama Hari": lama_hari,
                    "Status": bagian[3],
                }
                daftar_pinjam.append(data_pinjam)
    except FileNotFoundError:
        print("Error: File peminjaman tidak ditemukan!")

    return daftar_pinjam


def simpan_peminjaman(daftar_pinjam, nama_file="data/peminjaman.txt"):
    try:
        with open(nama_file, "w") as file:
            for pinjam in daftar_pinjam:
                baris = (
                    f"{pinjam['Kode Buku']}|"
                    f"{pinjam['Peminjam']}|"
                    f"{pinjam['Lama Hari']}|"
                    f"{pinjam['Status']}\n"
                )
                file.write(baris)
        print("Data peminjaman berhasil disimpan.")
        return True
    except (OSError, PermissionError):
        print("Error: Gagal menyimpan file peminjaman.")
        return False
    except KeyError:
        print("Error: Ada data peminjaman yang format key-nya tidak sesuai.")
        return False


def hitung_denda_pinjam(pinjam, batas_hari=BATAS_HARI, tarif_per_hari=DENDA_PER_HARI):
    try:
        lama_hari = int(pinjam["Lama Hari"])
    except (KeyError, ValueError, TypeError):
        return 0

    # kalau masih aktif dan belum lewat batas, anggap 0 dulu (atau tetap hitung sesuai kesepakatan tim)
    if lama_hari > batas_hari:
        hari_telat = lama_hari - batas_hari
        return hari_telat * tarif_per_hari
    else:
        return 0


def tampilkan_laporan(daftar_buku, daftar_pinjam):
    total_judul = len(daftar_buku)
    total_stok = 0
    judul_tersedia = 0

    for buku in daftar_buku:
        try:
            stok = int(buku["Stok"])
        except (KeyError, ValueError, TypeError):
            stok = 0

        total_stok = total_stok + stok
        if stok > 0:
            judul_tersedia = judul_tersedia + 1

    pinjam_aktif = 0
    total_denda = 0

    for pinjam in daftar_pinjam:
        status = str(pinjam.get("Status", "")).lower()
        if status == "dipinjam" or status == "aktif":
            pinjam_aktif = pinjam_aktif + 1
        total_denda = total_denda + hitung_denda_pinjam(pinjam)

    print("\n=== LAPORAN PERPUSTAKAAN ===")
    print(f"Total judul buku     : {total_judul}")
    print(f"Total stok eksemplar : {total_stok}")
    print(f"Judul tersedia       : {judul_tersedia}")
    print(f"Total transaksi      : {len(daftar_pinjam)}")
    print(f"Peminjaman aktif     : {pinjam_aktif}")
    print(f"Estimasi total denda : Rp {total_denda}")

if __name__ == "__main__":
    buku = baca_buku()
    pinjam = baca_peminjaman()
    pprint(buku)
    tampilkan_laporan(buku, pinjam)
