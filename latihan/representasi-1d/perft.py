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
    raise NotImplementedError


def perft(pos, player, depth, neighbors, circuits):
    """Jumlah semua jalur langkah sepanjang `depth` ply dari `pos`,
    dengan `player` jalan duluan.
      depth == 0                -> 1
      permainan sudah selesai   -> 0   (lihat winner)
      selain itu: jumlahkan perft setiap posisi sesudah setiap langkah,
                  dengan lawan yang jalan dan depth - 1."""
    raise NotImplementedError


def divide(pos, player, depth, neighbors, circuits):
    """Dict {(frm, to): perft sesudah langkah itu dengan kedalaman depth - 1}
    untuk setiap langkah pertama. Jumlah semua nilainya == perft(..., depth).
    Gunanya: mencari cabang mana yang angkanya salah."""
    raise NotImplementedError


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
    raise NotImplementedError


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
