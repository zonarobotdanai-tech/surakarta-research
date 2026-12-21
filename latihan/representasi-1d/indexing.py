"""Level 7: indexing posisi (combinatorial number system).

Isi setiap fungsi yang masih berisi `raise NotImplementedError`.
Butuh papan.py (Level 1-4) sudah selesai.
Jalankan:  python -m pytest -v -k level7

Tujuan: setiap posisi dengan b bidak Hitam dan w bidak Putih mendapat
nomor unik 0 .. class_size(b, w) - 1, dan nomor itu bisa dibalik lagi
menjadi posisi. Nomor ini adalah "alamat kotak" di endgame database.

Urutan yang dipakai: colex. Himpunan petak {c_1 < c_2 < ... < c_k} punya
    rank = C(c_k, k) + C(c_(k-1), k-1) + ... + C(c_1, 1)
"""

from papan import BLACK, EMPTY, N, WHITE

# ---------------------------------------------------------------------------
# Level 7a: tabel koefisien binomial (segitiga Pascal)
# ---------------------------------------------------------------------------

def build_binomial(nmax):
    """Tabel (nmax+1) x (nmax+1): table[n][k] == C(n, k), dan 0 jika k > n.
    Bangun dengan segitiga Pascal, TANPA math.comb:
        C(n, 0) = 1
        C(n, k) = C(n-1, k-1) + C(n-1, k)
    Seperti NEIGHBORS, tabel ini cukup dibuat sekali di awal program."""
    # Mulai dengan tabel berisi 0 semua. Sel dengan k > n tidak pernah diisi,
    # jadi otomatis tetap 0 (memang C(n, k) = 0 jika k > n).
    # Catatan: [[0] * m for ...] membuat list BARIS yang terpisah; [[0] * m] * m
    # akan membuat semua baris menunjuk ke list yang SAMA (bug klasik Python).
    table = [[0] * (nmax + 1) for _ in range(nmax + 1)]
    for n in range(nmax + 1):              # isi baris demi baris, dari atas ke bawah
        table[n][0] = 1                    # C(n, 0) = 1: satu cara memilih 0 benda
        for k in range(1, n + 1):          # k = 1 .. n (sisanya tetap 0)
            # Aturan Pascal: untuk memilih k dari n benda, lihat benda terakhir:
            #   - benda itu DIPILIH   -> pilih k-1 lagi dari n-1 sisanya
            #   - benda itu TIDAK     -> pilih k dari n-1 sisanya
            # Baris n-1 sudah selesai diisi, jadi kedua nilainya sudah tersedia.
            table[n][k] = table[n - 1][k - 1] + table[n - 1][k]
    return table


_BINOM = None


def binom(n, k):
    """C(n, k) dari tabel. Sudah jadi, tidak perlu diubah.
    Mengembalikan 0 jika k < 0 atau k > n."""
    global _BINOM
    if _BINOM is None:
        _BINOM = build_binomial(N)
    if k < 0 or k > n:
        return 0
    return _BINOM[n][k]


# ---------------------------------------------------------------------------
# Level 7b: rank dan unrank satu himpunan petak
# ---------------------------------------------------------------------------

def rank_subset(squares):
    """Rank colex dari himpunan petak. `squares` berisi angka berbeda, boleh
    tidak urut. Contoh: rank_subset((3, 7, 12)) == 244,
    rank_subset((1, 3)) == 4, rank_subset(()) == 0.
    Petunjuk: urutkan dulu, lalu anggota ke-i (mulai i = 1) menyumbang C(c_i, i)."""
    r = 0
    # sorted(): c_1 < c_2 < ... < c_k. enumerate(..., start=1) memberi
    # pasangan (i, c_i) dengan i = 1 untuk petak TERKECIL.
    for i, c in enumerate(sorted(squares), start=1):
        # C(c_i, i) = banyaknya himpunan yang SAMA di petak-petak yang lebih
        # besar, tetapi i petak terkecilnya semua berada di bawah c_i
        # -> himpunan itu datang SEBELUM kita dalam urutan colex.
        r += binom(c, i)
    # Contoh {3, 7, 12}: C(3,1) + C(7,2) + C(12,3) = 3 + 21 + 220 = 244.
    # Himpunan kosong: loop tidak berjalan, rank = 0 (satu-satunya himpunan).
    return r


def unrank_subset(r, k):
    """Kebalikan rank_subset: tuple k petak (urut kecil -> besar) dengan rank r.
    Contoh: unrank_subset(244, 3) == (3, 7, 12).
    Petunjuk (greedy), untuk i = k, k-1, ..., 1:
        cari c TERBESAR dengan binom(c, i) <= r
        (mulai dari c = i - 1, naikkan selama binom(c + 1, i) <= r),
        simpan c, lalu r -= binom(c, i)."""
    squares = []
    for i in range(k, 0, -1):              # mulai dari petak TERBESAR (suku C(c_k, k))
        # Petak ke-i paling kecil adalah i-1 (petak 0..i-2 di bawahnya diisi
        # i-1 bidak lain). C(i-1, i) = 0 <= r, jadi titik awal ini selalu sah.
        c = i - 1
        while binom(c + 1, i) <= r:        # naikkan c selama suku berikutnya masih
            c += 1                         # "muat" di sisa r -> c TERBESAR yang muat
        squares.append(c)                  # petak ke-i ditemukan
        r -= binom(c, i)                   # kurangi sumbangannya; sisanya untuk
                                           # petak-petak yang lebih kecil
    # Contoh r = 244, k = 3:
    #   i=3: C(12,3)=220 <= 244 < C(13,3)=286 -> c=12, sisa 24
    #   i=2: C(7,2)=21   <= 24  < C(8,2)=28   -> c=7,  sisa 3
    #   i=1: C(3,1)=3    <= 3   < C(4,1)=4    -> c=3,  sisa 0
    # Petak ditemukan dari besar ke kecil, jadi dibalik agar urut kecil -> besar.
    return tuple(reversed(squares))


# ---------------------------------------------------------------------------
# Level 7c: memadatkan nomor petak (petak yang sudah terisi dilewati)
# ---------------------------------------------------------------------------

def squares_of(pos, piece):
    """Tuple petak (urut) yang berisi `piece`."""
    # Periksa petak 0..35 berurutan dan ambil yang isinya `piece`.
    # Karena diperiksa berurutan, hasilnya otomatis urut kecil -> besar.
    return tuple(i for i in range(N) if pos[i] == piece)


def compress(sq, blocked):
    """Nomor baru petak `sq` jika semua petak di `blocked` dibuang dari papan.
    Sama dengan: sq dikurangi banyaknya petak di `blocked` yang lebih kecil dari sq.
    Contoh: compress(12, (3, 7)) == 10. `sq` tidak pernah ada di `blocked`."""
    # Setiap petak terblokir yang ada DI DEPAN sq (nomornya lebih kecil)
    # membuat sq maju satu nomor setelah petak itu dibuang.
    # Petak terblokir di BELAKANG sq tidak berpengaruh.
    # Contoh: 12 dengan blocked (3, 7): dua petak di depan -> 12 - 2 = 10.
    return sq - sum(1 for b in blocked if b < sq)


def expand(i, blocked):
    """Kebalikan compress: petak asli yang bernomor baru `i`.
    Contoh: expand(10, (3, 7)) == 12.
    Petunjuk: telusuri petak 0..35, lewati yang ada di `blocked`, hitung sampai i."""
    count = 0                              # nomor baru dari petak bebas yang sedang dilihat
    for sq in range(N):                    # telusuri petak asli 0..35 berurutan
        if sq in blocked:                  # petak terblokir tidak mendapat nomor baru
            continue
        if count == i:                     # ini petak bebas ke-i -> petak asli yang dicari
            return sq
        count += 1                         # lanjut ke petak bebas berikutnya
    # Hanya terjadi jika i >= banyaknya petak bebas: masukan tidak sah.
    raise ValueError(f"tidak ada petak bebas bernomor {i}")


# ---------------------------------------------------------------------------
# Level 7d: indeks posisi lengkap
# ---------------------------------------------------------------------------

def class_size(b, w):
    """Banyaknya posisi dengan b Hitam dan w Putih (tanpa giliran):
    C(36, b) * C(36 - b, w).   Contoh: class_size(2, 1) == 21420."""
    # Pilih b petak untuk Hitam dari 36, lalu w petak untuk Putih dari
    # 36 - b petak yang tersisa. Setiap pilihan Hitam bisa digabung dengan
    # setiap pilihan Putih, jadi jumlahnya dikalikan.
    return binom(N, b) * binom(N - b, w)


def position_index(pos):
    """Nomor posisi di kelasnya (b = jumlah Hitam, w = jumlah Putih):
        rank_H = rank_subset(petak Hitam)                       0 .. C(36,b)-1
        rank_P = rank_subset(petak Putih, dipadatkan tanpa petak Hitam)
                                                                0 .. C(36-b,w)-1
        indeks = rank_H * C(36 - b, w) + rank_P
    Contoh: Hitam {3, 7}, Putih {12}  ->  24 * 34 + 10 == 826."""
    black = squares_of(pos, BLACK)         # petak-petak Hitam, mis. (3, 7)
    white = squares_of(pos, WHITE)         # petak-petak Putih, mis. (12,)
    rank_h = rank_subset(black)            # nomor susunan Hitam, mis. 24
    # Putih tidak bisa berada di petak Hitam, jadi hanya 36 - b petak yang
    # mungkin. Nomori ulang petak-petak itu 0..35-b dengan compress, supaya
    # rank Putih padat di 0..C(36-b, w)-1 tanpa celah.
    rank_p = rank_subset(tuple(compress(s, black) for s in white))   # mis. rank {10} = 10
    # Sama seperti baris * 6 + kolom di Level 1: rank_h adalah "baris",
    # rank_p adalah "kolom", dan setiap "baris" berisi C(36-b, w) "kolom".
    return rank_h * binom(N - len(black), len(white)) + rank_p


def index_to_position(idx, b, w):
    """Kebalikan position_index: tuple 36 petak.
    Petunjuk: rank_H, rank_P = divmod(idx, C(36 - b, w)), lalu unrank keduanya,
    dan kembalikan petak Putih ke nomor aslinya dengan expand."""
    # Kebalikan dari "baris * lebar + kolom": divmod memisahkan keduanya,
    # sama seperti to_coord di Level 1. Contoh: divmod(826, 34) == (24, 10).
    rank_h, rank_p = divmod(idx, binom(N - b, w))
    black = unrank_subset(rank_h, b)       # 24 -> (3, 7)
    # unrank Putih memberi nomor PADAT (tanpa petak Hitam); expand
    # mengembalikannya ke nomor petak asli. Contoh: 10 -> 12.
    white = [expand(i, black) for i in unrank_subset(rank_p, w)]
    board = [EMPTY] * N                    # mulai dari papan kosong
    for s in black:                        # taruh bidak Hitam
        board[s] = BLACK
    for s in white:                        # taruh bidak Putih
        board[s] = WHITE
    return tuple(board)                    # posisi sebagai tuple, seperti di papan.py


def state_index(pos, player):
    """Nomor posisi + giliran: 2 * position_index(pos) + (0 jika BLACK, 1 jika WHITE)."""
    # Setiap posisi punya 2 keadaan (Hitam jalan / Putih jalan). Taruh
    # keduanya bersebelahan: posisi i -> keadaan 2i (Hitam) dan 2i+1 (Putih).
    # Polanya sama dengan baris * 6 + kolom, dengan "lebar baris" = 2.
    return 2 * position_index(pos) + (0 if player == BLACK else 1)


def state_from_index(s, b, w):
    """Kebalikan state_index: kembalikan (pos, player)."""
    idx, turn = divmod(s, 2)               # hasil bagi = nomor posisi, sisa = giliran
    player = BLACK if turn == 0 else WHITE # sisa 0 -> Hitam, sisa 1 -> Putih
    return index_to_position(idx, b, w), player


if __name__ == "__main__":
    print("rank {3, 7, 12} =", rank_subset((3, 7, 12)))
    print("unrank 244, k=3 =", unrank_subset(244, 3))
    for b, w in [(1, 1), (2, 1), (2, 2), (3, 2), (3, 3)]:
        print(f"{b} vs {w}: {class_size(b, w):>12,} posisi, "
              f"{2 * class_size(b, w):>12,} dengan giliran")
