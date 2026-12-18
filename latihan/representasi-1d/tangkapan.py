"""Level 5: tangkapan lewat lintasan (loop captures).

Isi setiap fungsi yang masih berisi `raise NotImplementedError`.
Butuh papan.py Level 1-4 sudah selesai.
Jalankan:  python -m pytest -v -k level5

Ingat aturan tangkapan:
  1. Bidak menyusuri lintasannya ke salah satu arah, melewati petak kosong.
  2. Harus melewati MINIMAL SATU loop.
  3. Berhenti di bidak pertama yang ditemui:
       lawan + sudah lewat loop  -> tangkapan sah
       bidak sendiri             -> terhalang
       lawan tapi belum lewat loop -> tidak sah
  4. Petak asal bidak yang bergerak dianggap KOSONG.
"""

from papan import BLACK, EMPTY, N, WHITE, all_normal_moves, to_index

# Posisi dalam daftar lintasan (0..23) yang DIIKUTI sebuah loop.
# Loop ada di antara posisi 5->6, 11->12, 17->18, dan 23->0.
LOOP_AFTER = {5, 11, 17, 23}

INNER = 1   # lintasan dalam: baris & kolom 1 dan 4
OUTER = 2   # lintasan luar:  baris & kolom 2 dan 3


def opponent(player):
    """BLACK -> WHITE, WHITE -> BLACK."""
    raise NotImplementedError


def build_circuit(k):
    """Urutan 24 INDEKS petak (0..35) dari lintasan k (k = 1 dalam, k = 2 luar).

    Polanya, dengan a = k dan b = 5 - k:
      posisi  0-5  : baris a ke KANAN   (kolom 0 sampai 5)
      posisi  6-11 : kolom b ke BAWAH   (baris 0 sampai 5)
      posisi 12-17 : baris b ke KIRI    (kolom 5 sampai 0)
      posisi 18-23 : kolom a ke ATAS    (baris 5 sampai 0)

    Contoh lintasan dalam (k = 1) dalam koordinat:
      (1,0) (1,1) ... (1,5) | (0,4) (1,4) ... (5,4) | (4,5) ... (4,0) | (5,1) ... (0,1)
    Cocokkan dulu pola ini dengan gambar Anda di kertas!
    """
    raise NotImplementedError


def passes_loop(p, direction):
    """True jika bergerak SATU langkah dari posisi p (0..23) ke arah `direction`
    (+1 atau -1) melewati sebuah loop.
      arah +1: lewat loop jika p ada di LOOP_AFTER
      arah -1: lewat loop jika posisi tujuan (p - 1) % 24 ada di LOOP_AFTER"""
    raise NotImplementedError


def captures_from(pos, frm, circuits):
    """Himpunan (set) semua tangkapan (frm, to) bidak di petak `frm`.

    `circuits` = list lintasan, misalnya [build_circuit(1), build_circuit(2)].
    Untuk SETIAP lintasan, untuk SETIAP posisi k di mana circuit[k] == frm
    (petak persilangan muncul dua kali!), untuk arah +1 dan -1:
      jalan paling banyak 24 langkah, hitung loop yang dilewati,
      petak frm dan petak kosong -> jalan terus,
      bidak pertama yang lain -> cek aturan, lalu berhenti.
    Jika petak frm kosong, kembalikan set()."""
    raise NotImplementedError


def all_captures(pos, player, circuits):
    """Semua tangkapan milik `player` sebagai list (frm, to), urut."""
    raise NotImplementedError


def all_moves(pos, player, neighbors, circuits):
    """Semua langkah sah `player`: langkah biasa + tangkapan, sebagai list (frm, to).
    Petunjuk: gabungkan all_normal_moves dari papan.py dengan all_captures."""
    raise NotImplementedError
