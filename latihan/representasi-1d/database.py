"""Level 8: endgame database pertama (retrograde analysis).

Butuh Level 1-7 sudah selesai.
Jalankan test:   python -m pytest -v -k level8
Bangun database: python database.py          (default: sampai 3 bidak)
                 python database.py 4        (sampai 4 bidak total)

Setiap kelas materi (b Hitam, w Putih) punya dua array sepanjang
2 * class_size(b, w), satu kotak untuk setiap keadaan (posisi + giliran),
dialamatkan dengan state_index dari Level 7:
    value[s]  = WIN / LOSS / DRAW   dilihat dari pemain yang giliran jalan
    dist[s]   = jarak dalam ply sampai semua bidak lawan habis (DTW),
                termasuk ply tangkapan terakhir; 0 untuk DRAW

Aturan (lihat proposal, bagian Introduction):
  - menang jika semua bidak lawan tertangkap;
  - tidak punya langkah sah (stalemate) = SERI;
  - posisi yang tidak pernah terlabeli = SERI karena pengulangan;
  - aturan 50 langkah diabaikan (nilai teoretis), seperti tablebase catur.

Algoritmanya sama dengan latihan retrograde di kertas, dihitung lapis demi
lapis menurut jarak n = 1, 2, 3, ...:
  MENANG-n : ada SATU langkah ke posisi KALAH-(n-1) bagi lawan
  KALAH-n  : SEMUA langkah menuju posisi MENANG bagi lawan, terjauh MENANG-(n-1)
  sisanya  : SERI
"""

import sys
import time

from indexing import class_size, state_from_index, state_index
from papan import BLACK, WHITE, apply_move, build_neighbors, count
from tangkapan import all_moves, build_circuit, opponent

DRAW = 0
WIN = 1
LOSS = 2
NAMES = {WIN: "MENANG", LOSS: "KALAH", DRAW: "SERI"}

# Penanda untuk anak di kelas yang SAMA (nilainya belum diketahui saat
# daftar anak dibuat). Anak di kelas lain (sesudah tangkapan) langsung
# disimpan nilainya, karena database kelas itu sudah selesai.
SAME = -1


def lookup(dbs, pos, player):
    """Nilai (value, dist) sebuah keadaan dari database yang sudah jadi.
    Kasus khusus: pemain yang giliran jalan sudah tidak punya bidak
    -> ia sudah KALAH, jarak 0 (permainan berakhir tepat sebelum gilirannya)."""
    own = count(pos, player)                      # bidak milik pemain giliran
    if own == 0:
        return LOSS, 0                            # semua bidaknya sudah tertangkap
    b, w = count(pos, BLACK), count(pos, WHITE)   # kelas materi posisi ini
    values, dists = dbs[(b, w)]                   # database kelas itu
    s = state_index(pos, player)                  # alamat kotaknya (Level 7)
    return values[s], dists[s]


def children_of(pos, player, b, w, dbs, neighbors, circuits):
    """Daftar anak satu keadaan, sekali hitung, dipakai di semua lapis.
    Setiap anak berupa pasangan:
      (SAME, indeks_keadaan)  -> anak di kelas yang sama (langkah biasa)
      (value, dist)           -> anak di kelas lain (tangkapan), nilai sudah pasti"""
    result = []
    enemy = opponent(player)
    for frm, to in all_moves(pos, player, neighbors, circuits):    # semua langkah sah
        child = apply_move(pos, frm, to)                          # posisi sesudahnya
        if pos[to] == enemy:                                      # tangkapan:
            # jumlah bidak lawan berkurang 1 -> kelas lebih kecil yang SUDAH
            # selesai dibangun. Nilai dilihat dari LAWAN (dia yang giliran).
            result.append(lookup(dbs, child, enemy))
        else:                                                     # langkah biasa:
            # kelas sama, nilainya baru diketahui selama pembangunan.
            result.append((SAME, state_index(child, enemy)))
    return result


def build_class(b, w, dbs, neighbors, circuits, verbose=False):
    """Bangun database satu kelas (b Hitam, w Putih). Semua kelas yang lebih
    kecil (yang bisa dicapai lewat tangkapan) harus sudah ada di `dbs`.
    Mengembalikan (values, dists)."""
    n_states = 2 * class_size(b, w)               # posisi x 2 giliran
    values = bytearray(n_states)                  # semua mulai DRAW (= 0, "belum tahu")
    dists = [0] * n_states
    known = bytearray(n_states)                   # 1 jika sudah berlabel MENANG/KALAH

    # --- Langkah 0: daftar anak setiap keadaan (seperti NEIGHBORS: sekali saja) ---
    children = []
    for s in range(n_states):
        pos, player = state_from_index(s, b, w)   # alamat -> posisi (Level 7)
        children.append(children_of(pos, player, b, w, dbs, neighbors, circuits))

    # Jarak terbesar yang mungkin datang dari kelas lain. Dipakai untuk tahu
    # kapan boleh berhenti: lapis yang kosong belum tentu akhir, karena anak
    # dari kelas lain bisa "baru berlaku" di lapis yang lebih jauh.
    max_exit = 0
    for ch in children:
        for v, d in ch:
            if v != SAME and v != DRAW:
                max_exit = max(max_exit, d)

    # --- Lapis n = 1, 2, 3, ... ---
    n = 1
    while True:
        new = []                                  # label lapis ini, ditulis SETELAH
                                                  # semua keadaan diperiksa, supaya lapis
                                                  # n hanya memakai label lapis < n
        for s in range(n_states):
            if known[s]:                          # sudah berlabel: lewati
                continue
            ch = children[s]
            win_here = False                      # ada anak KALAH-(n-1)?
            all_win = bool(ch)                    # semua anak MENANG? (False jika tanpa
                                                  # langkah: stalemate = SERI)
            worst = 0                             # jarak MENANG terjauh di antara anak
            for v, d in ch:
                if v == SAME:                     # anak di kelas sama: baca labelnya
                    if known[d]:
                        v, d = values[d], dists[d]
                    else:
                        v = DRAW                  # belum berlabel (mungkin nanti)
                # Aturan "cukup satu": anak KALAH bagi lawan pada jarak n-1.
                if v == LOSS and d == n - 1:
                    win_here = True
                    break
                # Aturan "harus semua": setiap anak MENANG bagi lawan
                # dengan jarak <= n-1 (yang lebih jauh belum "waktunya").
                if v != WIN or d > n - 1:
                    all_win = False
                else:
                    worst = max(worst, d)
            if win_here:
                new.append((s, WIN))              # MENANG-n (jarak terpendek, karena
                                                  # lapis diperiksa urut dari n kecil)
            elif all_win and worst == n - 1:
                new.append((s, LOSS))             # KALAH-n (jarak terjauh = n-1, +1)

        for s, v in new:                          # tulis semua label lapis n sekaligus
            values[s] = v
            dists[s] = n
            known[s] = 1
        if verbose and new:
            print(f"  lapis {n:3d}: {len(new):6d} keadaan baru")
        if not new and n > max_exit + 1:          # tidak ada label baru dan tidak ada
            break                                 # anak kelas lain yang masih menunggu
        n += 1

    # Yang tidak pernah berlabel tetap DRAW (0) dengan jarak 0: seri.
    return values, dists


def classes_up_to(max_pieces):
    """Semua kelas (b, w) dengan b, w >= 1 dan b + w <= max_pieces,
    urut dari jumlah bidak paling sedikit: tangkapan selalu menuju kelas
    yang lebih kecil, jadi kelas itu harus selesai lebih dulu."""
    return [(b, total - b)
            for total in range(2, max_pieces + 1)
            for b in range(1, total)]


def build_all(max_pieces, verbose=False):
    """Bangun semua database sampai `max_pieces` bidak total."""
    neighbors = build_neighbors()
    circuits = [build_circuit(1), build_circuit(2)]
    dbs = {}
    for b, w in classes_up_to(max_pieces):
        t0 = time.time()
        dbs[(b, w)] = build_class(b, w, dbs, neighbors, circuits, verbose=verbose)
        if verbose:
            print(f"{b} vs {w} selesai dalam {time.time() - t0:.1f} detik")
    return dbs


def save_class(path, values, dists):
    """Simpan satu kelas ke file biner: n byte nilai, lalu n byte jarak.
    Jarak muat di 1 byte (<= 255 ply) untuk database kecil ini; dicek di sini."""
    if max(dists, default=0) > 255:
        raise ValueError("jarak > 255 tidak muat di 1 byte")
    with open(path, "wb") as f:
        f.write(bytes(values))                    # nilai: 0 SERI, 1 MENANG, 2 KALAH
        f.write(bytes(dists))                     # jarak dalam ply


def load_class(path, b, w):
    """Muat satu kelas dari file. Ukuran file harus 2 * (2 * class_size(b, w))."""
    n_states = 2 * class_size(b, w)
    with open(path, "rb") as f:
        data = f.read()
    if len(data) != 2 * n_states:                 # cegah salah file / file rusak
        raise ValueError(f"{path}: ukuran {len(data)}, seharusnya {2 * n_states}")
    return bytearray(data[:n_states]), bytearray(data[n_states:])


def class_file(folder, b, w):
    """Nama file untuk kelas (b, w), misalnya db/2v1.bin."""
    return f"{folder}/{b}v{w}.bin"


def save_all(dbs, folder):
    """Simpan semua kelas di `dbs` ke `folder` (folder dibuat jika belum ada)."""
    import os
    os.makedirs(folder, exist_ok=True)
    for (b, w), (values, dists) in dbs.items():
        save_class(class_file(folder, b, w), values, dists)


def load_all(folder, max_pieces):
    """Muat semua kelas sampai `max_pieces` bidak dari `folder`."""
    return {(b, w): load_class(class_file(folder, b, w), b, w)
            for b, w in classes_up_to(max_pieces)}


def stats(values, dists):
    """Ringkasan satu kelas: jumlah dan persentase tiap label, jarak terjauh."""
    n = len(values)
    out = {}
    for v in (WIN, DRAW, LOSS):
        out[v] = sum(1 for x in values if x == v)
    longest_win = max((d for x, d in zip(values, dists) if x == WIN), default=0)
    longest_loss = max((d for x, d in zip(values, dists) if x == LOSS), default=0)
    return {"states": n, "win": out[WIN], "draw": out[DRAW], "loss": out[LOSS],
            "longest_win": longest_win, "longest_loss": longest_loss}


if __name__ == "__main__":
    max_pieces = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    t_start = time.time()
    dbs = build_all(max_pieces, verbose=False)
    print(f"{'kelas':>7} {'keadaan':>9} {'MENANG':>8} {'SERI':>8} {'KALAH':>8}"
          f" {'MENANG terjauh':>15} {'KALAH terjauh':>14}")
    for (b, w), (values, dists) in dbs.items():
        st = stats(values, dists)
        n = st["states"]
        print(f"{b:>3} v {w:<2} {n:>9,} {100 * st['win'] / n:>7.1f}% "
              f"{100 * st['draw'] / n:>7.1f}% {100 * st['loss'] / n:>7.1f}%"
              f" {st['longest_win']:>12} ply {st['longest_loss']:>11} ply")
    print(f"total waktu: {time.time() - t_start:.1f} detik")
