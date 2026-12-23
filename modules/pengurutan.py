"""
Perpustakaan Mini - Modul Pencarian & Pengurutan
------------------------------------------------
Fitur:
  PENCARIAN
    1. Cari berdasarkan judul / penulis / kategori (tidak peka huruf besar-kecil)
    2. Cari multi-kata kunci (semua kata harus cocok)
    3. Cari mirip / toleran typo (fuzzy search)
    4. Cari ISBN dengan Binary Search
    5. Filter gabungan (kategori, rentang tahun, hanya yang tersedia)
  PENGURUTAN
    6. Urutkan berdasarkan field apa saja (naik / turun)
    7. Urutkan multi-kriteria (mis. kategori lalu tahun)
    8. Algoritma manual: Bubble, Insertion, Merge, Quick Sort (untuk belajar)
  TAMBAHAN
    9. Pagination (tampil per halaman)
   10. Riwayat pencarian
   11. Statistik singkat koleksi
"""

from dataclasses import dataclass
from difflib import SequenceMatcher


# ----------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------
@dataclass
class Buku:
    isbn: str
    judul: str
    penulis: str
    tahun: int
    kategori: str
    tersedia: bool = True

    def __str__(self):
        status = "Tersedia" if self.tersedia else "Dipinjam"
        return (f"[{self.isbn}] {self.judul} - {self.penulis} "
                f"({self.tahun}) | {self.kategori} | {status}")


DATA_CONTOH = [
    Buku("9786020000011", "Laskar Pelangi", "Andrea Hirata", 2005, "Novel", True),
    Buku("9786020000028", "Bumi Manusia", "Pramoedya Ananta Toer", 1980, "Novel", False),
    Buku("9786020000035", "Atomic Habits", "James Clear", 2018, "Pengembangan Diri", True),
    Buku("9786020000042", "Filosofi Teras", "Henry Manampiring", 2018, "Pengembangan Diri", True),
    Buku("9786020000059", "Python Crash Course", "Eric Matthes", 2019, "Teknologi", True),
    Buku("9786020000066", "Clean Code", "Robert C. Martin", 2008, "Teknologi", False),
    Buku("9786020000073", "Sapiens", "Yuval Noah Harari", 2011, "Sejarah", True),
    Buku("9786020000080", "Negeri 5 Menara", "Ahmad Fuadi", 2009, "Novel", True),
    Buku("9786020000097", "Algoritma dan Pemrograman", "Rinaldi Munir", 2016, "Teknologi", True),
    Buku("9786020000103", "Sejarah Indonesia Modern", "M.C. Ricklefs", 2008, "Sejarah", True),
]


# ----------------------------------------------------------------------
# Pencarian
# ----------------------------------------------------------------------
class Pencarian:
    def __init__(self, koleksi):
        self.koleksi = koleksi
        self.riwayat = []

    def _catat(self, jenis, kata):
        self.riwayat.append(f"{jenis}: {kata}")

    # 1. Cari berdasarkan satu field (substring)
    def cari(self, field, kata):
        kata = kata.lower().strip()
        self._catat(field, kata)
        return [b for b in self.koleksi if kata in str(getattr(b, field)).lower()]

    # 2. Multi-kata kunci: semua kata harus ada di judul/penulis/kategori
    def cari_multi(self, kalimat):
        kata_kunci = kalimat.lower().split()
        self._catat("multi", kalimat)
        hasil = []
        for b in self.koleksi:
            teks = f"{b.judul} {b.penulis} {b.kategori}".lower()
            if all(k in teks for k in kata_kunci):
                hasil.append(b)
        return hasil

    # 3. Fuzzy search: toleran salah ketik, diurutkan dari paling mirip
    def cari_mirip(self, kata, ambang=0.6):
        kata = kata.lower().strip()
        self._catat("mirip", kata)
        hasil = []
        for b in self.koleksi:
            skor = max(
                SequenceMatcher(None, kata, b.judul.lower()).ratio(),
                SequenceMatcher(None, kata, b.penulis.lower()).ratio(),
                # cocok juga jika kata ada sebagai potongan judul
                1.0 if kata in b.judul.lower() else 0.0,
            )
            if skor >= ambang:
                hasil.append((skor, b))
        hasil.sort(key=lambda x: x[0], reverse=True)
        return [b for _, b in hasil]

    # 4. Binary search ISBN (koleksi akan diurutkan dulu berdasarkan ISBN)
    def cari_isbn(self, isbn):
        self._catat("isbn", isbn)
        data = sorted(self.koleksi, key=lambda b: b.isbn)
        kiri, kanan = 0, len(data) - 1
        while kiri <= kanan:
            tengah = (kiri + kanan) // 2
            if data[tengah].isbn == isbn:
                return data[tengah]
            if data[tengah].isbn < isbn:
                kiri = tengah + 1
            else:
                kanan = tengah - 1
        return None

    # 5. Filter gabungan
    def filter(self, kategori=None, tahun_min=None, tahun_max=None, hanya_tersedia=False):
        self._catat("filter", f"{kategori}, {tahun_min}-{tahun_max}, tersedia={hanya_tersedia}")
        hasil = self.koleksi
        if kategori:
            hasil = [b for b in hasil if b.kategori.lower() == kategori.lower()]
        if tahun_min is not None:
            hasil = [b for b in hasil if b.tahun >= tahun_min]
        if tahun_max is not None:
            hasil = [b for b in hasil if b.tahun <= tahun_max]
        if hanya_tersedia:
            hasil = [b for b in hasil if b.tersedia]
        return hasil


# ----------------------------------------------------------------------
# Pengurutan
# ----------------------------------------------------------------------
class Pengurutan:
    FIELD_VALID = ("judul", "penulis", "tahun", "kategori", "isbn")

    # 6. Urut berdasarkan satu field
    @staticmethod
    def urutkan(koleksi, field="judul", turun=False):
        if field not in Pengurutan.FIELD_VALID:
            raise ValueError(f"Field harus salah satu dari {Pengurutan.FIELD_VALID}")
        return sorted(
            koleksi,
            key=lambda b: str(getattr(b, field)).lower()
            if isinstance(getattr(b, field), str) else getattr(b, field),
            reverse=turun,
        )

    # 7. Urut multi-kriteria, mis. [("kategori", False), ("tahun", True)]
    @staticmethod
    def urutkan_multi(koleksi, kriteria):
        hasil = list(koleksi)
        # sort stabil: urutkan dari kriteria paling akhir ke paling awal
        for field, turun in reversed(kriteria):
            hasil = Pengurutan.urutkan(hasil, field, turun)
        return hasil

    # 8. Algoritma manual (key = fungsi pengambil nilai)
    @staticmethod
    def bubble_sort(data, key):
        a = list(data)
        n = len(a)
        for i in range(n):
            tukar = False
            for j in range(n - i - 1):
                if key(a[j]) > key(a[j + 1]):
                    a[j], a[j + 1] = a[j + 1], a[j]
                    tukar = True
            if not tukar:
                break
        return a

    @staticmethod
    def insertion_sort(data, key):
        a = list(data)
        for i in range(1, len(a)):
            sisip = a[i]
            j = i - 1
            while j >= 0 and key(a[j]) > key(sisip):
                a[j + 1] = a[j]
                j -= 1
            a[j + 1] = sisip
        return a

    @staticmethod
    def merge_sort(data, key):
        if len(data) <= 1:
            return list(data)
        tengah = len(data) // 2
        kiri = Pengurutan.merge_sort(data[:tengah], key)
        kanan = Pengurutan.merge_sort(data[tengah:], key)
        hasil, i, j = [], 0, 0
        while i < len(kiri) and j < len(kanan):
            if key(kiri[i]) <= key(kanan[j]):
                hasil.append(kiri[i]); i += 1
            else:
                hasil.append(kanan[j]); j += 1
        return hasil + kiri[i:] + kanan[j:]

    @staticmethod
    def quick_sort(data, key):
        if len(data) <= 1:
            return list(data)
        pivot = key(data[len(data) // 2])
        kecil = [x for x in data if key(x) < pivot]
        sama = [x for x in data if key(x) == pivot]
        besar = [x for x in data if key(x) > pivot]
        return Pengurutan.quick_sort(kecil, key) + sama + Pengurutan.quick_sort(besar, key)


# ----------------------------------------------------------------------
# Tambahan: tampilan, pagination, statistik
# ----------------------------------------------------------------------
def tampilkan(daftar, judul="Hasil"):
    print(f"\n=== {judul} ({len(daftar)} buku) ===")
    if not daftar:
        print("  (tidak ada hasil)")
    for i, b in enumerate(daftar, 1):
        print(f"  {i}. {b}")


def halaman(daftar, nomor=1, per_halaman=5):
    """9. Pagination: ambil satu halaman dari daftar."""
    total = max(1, -(-len(daftar) // per_halaman))  # pembulatan ke atas
    nomor = min(max(1, nomor), total)
    awal = (nomor - 1) * per_halaman
    return daftar[awal:awal + per_halaman], nomor, total


def statistik(koleksi):
    """11. Ringkasan koleksi."""
    kategori = {}
    for b in koleksi:
        kategori[b.kategori] = kategori.get(b.kategori, 0) + 1
    print("\n=== Statistik Koleksi ===")
    print(f"  Total buku    : {len(koleksi)}")
    print(f"  Tersedia      : {sum(b.tersedia for b in koleksi)}")
    print(f"  Dipinjam      : {sum(not b.tersedia for b in koleksi)}")
    print(f"  Terbit tertua : {min(b.tahun for b in koleksi)}")
    print(f"  Terbit terbaru: {max(b.tahun for b in koleksi)}")
    for k, n in sorted(kategori.items()):
        print(f"  - {k}: {n} buku")


# ----------------------------------------------------------------------
# Menu interaktif
# ----------------------------------------------------------------------
def menu():
    koleksi = list(DATA_CONTOH)
    cari = Pencarian(koleksi)
    while True:
        print("""
===== PERPUSTAKAAN MINI: Pencarian & Pengurutan =====
 1. Cari judul           6. Urutkan (1 kriteria)
 2. Cari penulis         7. Urutkan (multi kriteria)
 3. Cari multi-kata      8. Bandingkan algoritma sort
 4. Cari mirip (typo)    9. Filter gabungan
 5. Cari ISBN (binary)  10. Riwayat pencarian
11. Statistik            0. Keluar""")
        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            tampilkan(cari.cari("judul", input("Judul: ")))
        elif pilih == "2":
            tampilkan(cari.cari("penulis", input("Penulis: ")))
        elif pilih == "3":
            tampilkan(cari.cari_multi(input("Kata kunci (pisah spasi): ")))
        elif pilih == "4":
            tampilkan(cari.cari_mirip(input("Kata (boleh typo): ")))
        elif pilih == "5":
            b = cari.cari_isbn(input("ISBN: ").strip())
            print(f"\n  {b}" if b else "\n  ISBN tidak ditemukan.")
        elif pilih == "6":
            f = input(f"Urut berdasarkan {Pengurutan.FIELD_VALID}: ").strip()
            turun = input("Turun? (y/n): ").strip().lower() == "y"
            try:
                hasil = Pengurutan.urutkan(koleksi, f, turun)
            except ValueError as e:
                print(" ", e)
                continue
            hal = 1
            while True:
                bagian, hal, total = halaman(hasil, hal, 5)
                tampilkan(bagian, f"Urut {f} - halaman {hal}/{total}")
                nav = input("[n]ext / [p]rev / [enter] selesai: ").strip().lower()
                if nav == "n": hal += 1
                elif nav == "p": hal -= 1
                else: break
        elif pilih == "7":
            hasil = Pengurutan.urutkan_multi(koleksi, [("kategori", False), ("tahun", True)])
            tampilkan(hasil, "Kategori (A-Z), lalu tahun (terbaru dulu)")
        elif pilih == "8":
            kunci = lambda b: b.tahun
            for nama, fn in [("Bubble", Pengurutan.bubble_sort),
                             ("Insertion", Pengurutan.insertion_sort),
                             ("Merge", Pengurutan.merge_sort),
                             ("Quick", Pengurutan.quick_sort)]:
                tampilkan(fn(koleksi, kunci), f"{nama} Sort (berdasarkan tahun)")
        elif pilih == "9":
            kat = input("Kategori (kosong = semua): ").strip() or None
            tmin = input("Tahun min (kosong = bebas): ").strip()
            tmax = input("Tahun max (kosong = bebas): ").strip()
            ada = input("Hanya yang tersedia? (y/n): ").strip().lower() == "y"
            tampilkan(cari.filter(kat,
                                  int(tmin) if tmin.isdigit() else None,
                                  int(tmax) if tmax.isdigit() else None,
                                  ada))
        elif pilih == "10":
            print("\n=== Riwayat Pencarian ===")
            for i, r in enumerate(cari.riwayat, 1):
                print(f"  {i}. {r}")
            if not cari.riwayat:
                print("  (kosong)")
        elif pilih == "11":
            statistik(koleksi)
        elif pilih == "0":
            print("Sampai jumpa!")
            break
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    menu()
