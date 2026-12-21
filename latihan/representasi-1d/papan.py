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
    # Setiap baris berisi SIZE (6) petak. Untuk sampai ke baris `row`,
    # kita melewati `row` baris penuh = row * 6 petak, lalu maju `col`
    # petak lagi di baris itu.  Contoh: (2, 3) -> 2*6 + 3 = 15.
    return row * SIZE + col


def to_coord(i):
    """indeks 0..35 -> (baris, kolom).   Contoh: to_coord(15) == (2, 3)
    Petunjuk: divmod."""
    # Kebalikan dari to_index. divmod(i, 6) memberi (i // 6, i % 6):
    # - hasil bagi  = berapa baris penuh sudah dilewati  -> nomor baris
    # - sisa bagi   = posisi di dalam baris itu          -> nomor kolom
    # Contoh: divmod(15, 6) == (2, 3).
    return divmod(i, SIZE)


def in_board(row, col):
    """True jika (baris, kolom) ada di dalam papan 6x6."""
    # Petak sah jika baris DAN kolom sama-sama di rentang 0..5.
    # Perbandingan berantai `0 <= row < SIZE` sama dengan
    # `0 <= row and row < SIZE`. Nilai negatif atau >= 6 berarti di luar papan.
    return 0 <= row < SIZE and 0 <= col < SIZE


# ---------------------------------------------------------------------------
# Level 2: membuat posisi (tuple 36 elemen)
# ---------------------------------------------------------------------------

def empty_position():
    """Tuple berisi 36 EMPTY."""
    # (EMPTY,) adalah tuple berisi satu elemen (koma wajib, tanpa koma
    # hanya angka biasa). Dikali N menghasilkan tuple 36 elemen EMPTY.
    return (EMPTY,) * N


def initial_position():
    """Posisi awal: WHITE di baris 0 dan 1, BLACK di baris 4 dan 5,
    baris 2 dan 3 kosong. Kembalikan tuple 36 elemen."""
    # Dua baris = 2 * SIZE = 12 petak. Posisi awal adalah tiga potongan
    # yang disambung dengan `+` (menyambung tuple membuat tuple baru):
    return ((WHITE,) * (2 * SIZE)      # indeks 0..11  : baris 0-1 Putih
            + (EMPTY,) * (2 * SIZE)    # indeks 12..23 : baris 2-3 kosong
            + (BLACK,) * (2 * SIZE))   # indeks 24..35 : baris 4-5 Hitam


def count(pos, piece):
    """Jumlah petak di `pos` yang berisi `piece`."""
    # Method bawaan tuple .count(x) menghitung berapa kali x muncul.
    # Contoh: count(posisi_awal, BLACK) == 12.
    return pos.count(piece)


def to_string(pos):
    """Papan sebagai teks 6 baris, setiap petak satu simbol dari SYMBOLS,
    dipisah spasi, baris dipisah '\\n'. Contoh baris pertama posisi awal:
    'W W W W W W'"""
    lines = []                                   # tempat menampung 6 baris teks
    for r in range(SIZE):                        # r = 0..5, satu putaran per baris
        row = pos[r * SIZE:(r + 1) * SIZE]       # potong 6 petak milik baris r,
                                                 # mis. r=1 -> pos[6:12]
        symbols = [SYMBOLS[p] for p in row]      # ubah angka 0/1/2 jadi "." "B" "W"
        lines.append(" ".join(symbols))          # gabung dengan spasi HANYA di antara
                                                 # simbol (tidak ada spasi di ujung)
    return "\n".join(lines)                      # gabung 6 baris dengan baris baru;
                                                 # tidak ada "\n" di akhir teks


# ---------------------------------------------------------------------------
# Level 3: mengubah posisi tanpa mengubah tuple (copy-make)
# ---------------------------------------------------------------------------

def place(pos, i, piece):
    """Kembalikan posisi BARU dengan petak i berisi `piece`.
    `pos` yang lama tidak boleh berubah."""
    board = list(pos)      # 1. salin: list() membuat list BARU dari isi tuple,
                           #    jadi mengubah `board` tidak menyentuh `pos`
    board[i] = piece       # 2. ubah salinannya (tuple tidak bisa diubah, list bisa)
    return tuple(board)    # 3. "potret" lagi jadi tuple baru yang tidak bisa diubah


def apply_move(pos, frm, to):
    """Kembalikan posisi BARU sesudah bidak di petak `frm` pindah ke petak `to`.
    Petak `frm` menjadi EMPTY. Jika `to` berisi bidak lawan, bidak itu hilang
    (tertimpa). `pos` yang lama tidak boleh berubah.
    Langkah: salin ke list -> ubah -> kembalikan sebagai tuple."""
    board = list(pos)      # salin dulu supaya `pos` lama tetap utuh
    board[to] = pos[frm]   # isi petak tujuan dengan bidak dari petak asal.
                           # Bidak lawan di `to` (kalau ada) otomatis tertimpa
                           # = tertangkap. Dibaca dari `pos`, jadi aman walau
                           # urutan baris ini dan berikutnya ditukar.
    board[frm] = EMPTY     # petak asal sekarang kosong
    return tuple(board)    # kembalikan sebagai posisi baru


# ---------------------------------------------------------------------------
# Level 4: tetangga dan langkah biasa
# ---------------------------------------------------------------------------

def build_neighbors():
    """List berisi 36 list. Elemen ke-i = indeks semua tetangga petak i
    di 8 arah (horizontal, vertikal, diagonal), urut dari kecil ke besar.
    Contoh: build_neighbors()[0] == [1, 6, 7]"""
    neighbors = []                              # hasil akhir: 36 list
    for i in range(N):                          # untuk setiap petak 0..35
        r, c = to_coord(i)                      # kerja di koordinat (baris, kolom),
                                                # BUKAN dengan i-1 / i+1, supaya
                                                # petak 5 dan 6 tidak dianggap tetangga
        nb = []                                 # tetangga petak i
        for dr in (-1, 0, 1):                   # geser baris: atas, tetap, bawah
            for dc in (-1, 0, 1):               # geser kolom: kiri, tetap, kanan
                if dr == 0 and dc == 0:         # (0, 0) = petak itu sendiri,
                    continue                    # bukan tetangga -> lewati
                nr, nc = r + dr, c + dc         # koordinat calon tetangga
                if in_board(nr, nc):            # buang yang keluar papan
                    nb.append(to_index(nr, nc)) # simpan sebagai indeks 1D
        neighbors.append(sorted(nb))            # urutkan kecil -> besar
    return neighbors


def normal_moves(pos, i, neighbors):
    """Semua petak tujuan langkah biasa (bukan tangkapan) bidak di petak i:
    tetangga yang KOSONG. Urut dari kecil ke besar.
    Jika petak i kosong, kembalikan []."""
    if pos[i] == EMPTY:                         # tidak ada bidak -> tidak ada langkah
        return []
    # Langkah biasa = pindah satu petak ke tetangga yang kosong.
    # neighbors[i] sudah terurut, jadi hasil filter ini juga otomatis terurut.
    return [j for j in neighbors[i] if pos[j] == EMPTY]


def all_normal_moves(pos, player, neighbors):
    """Semua langkah biasa milik `player` sebagai list (frm, to),
    urut berdasarkan frm lalu to."""
    moves = []                                  # daftar pasangan (asal, tujuan)
    for frm in range(N):                        # periksa petak 0..35 berurutan,
                                                # sehingga hasil terurut menurut frm
        if pos[frm] != player:                  # hanya bidak milik `player`
            continue
        for to in normal_moves(pos, frm, neighbors):   # tujuan sudah terurut
            moves.append((frm, to))             # simpan sebagai tuple (frm, to)
    return moves


if __name__ == "__main__":
    # Coba lihat hasilnya:  python papan.py
    print(to_string(initial_position()))
