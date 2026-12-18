"""Latihan: representasi papan Surakarta sebagai tuple 1D berisi 36 petak.

Isi setiap fungsi yang masih berisi `raise NotImplementedError`.
Jalankan test dari folder ini:  python -m pytest -v
Kerjakan berurutan (Level 1, 2, 3, 4). Lihat SOAL.md untuk penjelasan.

Penomoran petak (baris dan kolom dihitung dari 0):

     kol: 0  1  2  3  4  5
 baris 0   0  1  2  3  4  5
 baris 1   6  7  8  9 10 11
 baris 2  12 13 14 15 16 17
 baris 3  18 19 20 21 22 23
 baris 4  24 25 26 27 28 29
 baris 5  30 31 32 33 34 35
"""

SIZE = 6
N = SIZE * SIZE   # 36 petak

EMPTY = 0
BLACK = 1
WHITE = 2

SYMBOLS = {EMPTY: ".", BLACK: "B", WHITE: "W"}


# ---------------------------------------------------------------------------
# Level 1: koordinat <-> indeks
# ---------------------------------------------------------------------------

def to_index(row, col):
    """(baris, kolom) -> indeks 0..35.   Contoh: to_index(2, 3) == 15"""
    raise NotImplementedError


def to_coord(i):
    """indeks 0..35 -> (baris, kolom).   Contoh: to_coord(15) == (2, 3)
    Petunjuk: divmod."""
    raise NotImplementedError


def in_board(row, col):
    """True jika (baris, kolom) ada di dalam papan 6x6."""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Level 2: membuat posisi (tuple 36 elemen)
# ---------------------------------------------------------------------------

def empty_position():
    """Tuple berisi 36 EMPTY."""
    raise NotImplementedError


def initial_position():
    """Posisi awal: WHITE di baris 0 dan 1, BLACK di baris 4 dan 5,
    baris 2 dan 3 kosong. Kembalikan tuple 36 elemen."""
    raise NotImplementedError


def count(pos, piece):
    """Jumlah petak di `pos` yang berisi `piece`."""
    raise NotImplementedError


def to_string(pos):
    """Papan sebagai teks 6 baris, setiap petak satu simbol dari SYMBOLS,
    dipisah spasi, baris dipisah '\\n'. Contoh baris pertama posisi awal:
    'W W W W W W'"""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Level 3: mengubah posisi tanpa mengubah tuple (copy-make)
# ---------------------------------------------------------------------------

def place(pos, i, piece):
    """Kembalikan posisi BARU dengan petak i berisi `piece`.
    `pos` yang lama tidak boleh berubah."""
    raise NotImplementedError


def apply_move(pos, frm, to):
    """Kembalikan posisi BARU sesudah bidak di petak `frm` pindah ke petak `to`.
    Petak `frm` menjadi EMPTY. Jika `to` berisi bidak lawan, bidak itu hilang
    (tertimpa). `pos` yang lama tidak boleh berubah.
    Langkah: salin ke list -> ubah -> kembalikan sebagai tuple."""
    raise NotImplementedError


# ---------------------------------------------------------------------------
# Level 4: tetangga dan langkah biasa
# ---------------------------------------------------------------------------

def build_neighbors():
    """List berisi 36 list. Elemen ke-i = indeks semua tetangga petak i
    di 8 arah (horizontal, vertikal, diagonal), urut dari kecil ke besar.
    Contoh: build_neighbors()[0] == [1, 6, 7]"""
    raise NotImplementedError


def normal_moves(pos, i, neighbors):
    """Semua petak tujuan langkah biasa (bukan tangkapan) bidak di petak i:
    tetangga yang KOSONG. Urut dari kecil ke besar.
    Jika petak i kosong, kembalikan []."""
    raise NotImplementedError


def all_normal_moves(pos, player, neighbors):
    """Semua langkah biasa milik `player` sebagai list (frm, to),
    urut berdasarkan frm lalu to."""
    raise NotImplementedError


if __name__ == "__main__":
    # Coba lihat hasilnya:  python papan.py
    print(to_string(initial_position()))
