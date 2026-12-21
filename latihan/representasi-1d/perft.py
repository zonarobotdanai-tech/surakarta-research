"""Level 6: perft dan permainan acak (random games).

Isi setiap fungsi yang masih berisi `raise NotImplementedError`.
Butuh papan.py (Level 1-4) dan tangkapan.py (Level 5) sudah selesai.
Jalankan:  python -m pytest -v -k level6
Coba juga:  python perft.py
"""

import random

from papan import (BLACK, EMPTY, WHITE, apply_move, build_neighbors, count,
                   initial_position)
from tangkapan import all_moves, build_circuit, opponent


def winner(pos):
    """BLACK jika WHITE tidak punya bidak lagi, WHITE jika BLACK tidak punya
    bidak lagi, selain itu None."""
    if count(pos, WHITE) == 0:     # semua bidak Putih sudah tertangkap
        return BLACK               # -> Hitam menang
    if count(pos, BLACK) == 0:     # semua bidak Hitam sudah tertangkap
        return WHITE               # -> Putih menang
    return None                    # kedua pihak masih punya bidak: belum selesai


def perft(pos, player, depth, neighbors, circuits):
    """Jumlah semua jalur langkah sepanjang `depth` ply dari `pos`,
    dengan `player` jalan duluan.
      depth == 0                -> 1
      permainan sudah selesai   -> 0   (lihat winner)
      selain itu: jumlahkan perft setiap posisi sesudah setiap langkah,
                  dengan lawan yang jalan dan depth - 1."""
    if depth == 0:                 # sudah sampai kedalaman yang diminta:
        return 1                   # jalur ini dihitung sebagai SATU daun
    if winner(pos) is not None:    # permainan sudah berakhir sebelum kedalaman
        return 0                   # tercapai: tidak ada jalur yang bisa diteruskan
    total = 0
    for frm, to in all_moves(pos, player, neighbors, circuits):   # setiap langkah sah
        child = apply_move(pos, frm, to)                          # posisi sesudahnya
        # Rekursi: sekarang giliran lawan, sisa kedalaman berkurang 1.
        total += perft(child, opponent(player), depth - 1, neighbors, circuits)
    return total                   # jumlah daun dari semua cabang
                                   # (jika tidak ada langkah sah, hasilnya 0)


def divide(pos, player, depth, neighbors, circuits):
    """Dict {(frm, to): perft sesudah langkah itu dengan kedalaman depth - 1}
    untuk setiap langkah pertama. Jumlah semua nilainya == perft(..., depth).
    Gunanya: mencari cabang mana yang angkanya salah."""
    result = {}
    for frm, to in all_moves(pos, player, neighbors, circuits):   # setiap langkah pertama
        child = apply_move(pos, frm, to)                          # mainkan langkah itu
        # Hitung perft cabang ini SAJA (lawan jalan, kedalaman - 1),
        # lalu simpan dengan langkahnya sebagai key.
        result[(frm, to)] = perft(child, opponent(player), depth - 1,
                                  neighbors, circuits)
    return result                  # sum(result.values()) == perft(pos, ..., depth)


def random_game(rng, neighbors, circuits, max_ply=500):
    """Mainkan satu permainan dengan langkah acak dari posisi awal, BLACK jalan duluan.

    `rng` adalah random.Random(...) supaya hasilnya bisa diulang.
    Setiap ply: ambil all_moves, pilih satu dengan rng.choice, jalankan.
    Periksa invariant setiap ply (pakai assert):
      - jumlah bidak masing-masing pemain tidak pernah bertambah
      - langkah biasa: jumlah bidak tidak berubah
      - tangkapan: bidak lawan berkurang tepat 1

    Kembalikan dict:
      {"winner": BLACK / WHITE / None,
       "reason": "capture-all" | "no-moves" | "max-ply",
       "ply": jumlah ply yang dimainkan,
       "final": posisi terakhir}"""
    pos = initial_position()           # mulai dari posisi awal
    player = BLACK                     # Hitam jalan duluan
    ply = 0                            # jumlah langkah (setengah giliran) yang sudah dimainkan

    while ply < max_ply:               # berhenti paksa jika permainan terlalu panjang
        moves = all_moves(pos, player, neighbors, circuits)
        if not moves:                  # pemain giliran tidak punya langkah sah:
            return {"winner": None, "reason": "no-moves", "ply": ply, "final": pos}

        frm, to = rng.choice(moves)    # pilih acak; rng tetap -> hasil bisa diulang
        enemy = opponent(player)
        own_before = count(pos, player)          # catat jumlah bidak SEBELUM langkah
        enemy_before = count(pos, enemy)
        is_capture = pos[to] == enemy            # tujuan berisi lawan = tangkapan

        pos = apply_move(pos, frm, to)           # jalankan langkah
        ply += 1

        # Invariant: aturan yang harus SELALU benar. Jika gagal, ada bug.
        assert count(pos, player) == own_before            # bidak sendiri tidak pernah
                                                           # bertambah atau hilang
        if is_capture:
            assert count(pos, enemy) == enemy_before - 1   # tangkapan: lawan berkurang 1
        else:
            assert pos[to] == player and count(pos, enemy) == enemy_before
                                                           # langkah biasa: jumlah tetap

        w = winner(pos)                          # apakah lawan sudah habis?
        if w is not None:
            return {"winner": w, "reason": "capture-all", "ply": ply, "final": pos}

        player = enemy                           # ganti giliran

    # Keluar dari loop = mencapai batas ply tanpa pemenang.
    return {"winner": None, "reason": "max-ply", "ply": ply, "final": pos}


if __name__ == "__main__":
    nb = build_neighbors()
    circuits = [build_circuit(1), build_circuit(2)]
    for d in range(1, 5):
        print(f"perft({d}) =", perft(initial_position(), BLACK, d, nb, circuits))

    rng = random.Random(2026)
    hasil = [random_game(rng, nb, circuits) for _ in range(1000)]
    for key in ("capture-all", "no-moves", "max-ply"):
        print(key, sum(1 for h in hasil if h["reason"] == key))
    print("menang Hitam:", sum(1 for h in hasil if h["winner"] == BLACK))
    print("menang Putih:", sum(1 for h in hasil if h["winner"] == WHITE))
    print("rata-rata ply:", sum(h["ply"] for h in hasil) / len(hasil))
