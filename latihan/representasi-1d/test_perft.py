"""Test Level 6 (perft.py).  Jalankan:  python -m pytest -v -k level6

Angka acuan perft di bawah dihitung dengan dua implementasi yang berbeda cara
kerjanya dan hasilnya cocok. Aturan yang dipakai: tangkapan minimal 1 loop,
petak asal dianggap kosong, aturan seri (pengulangan / 50 langkah) diabaikan.
"""

import random

import pytest

from papan import (BLACK, EMPTY, WHITE, build_neighbors, count,
                   empty_position, initial_position, to_index)
from perft import divide, perft, random_game, winner
from tangkapan import build_circuit


def posisi(hitam, putih):
    """Bantuan test. Sengaja tidak memakai fungsi dari papan.py, supaya file test
    ini tetap bisa dimuat walaupun papan.py belum selesai."""
    p = [EMPTY] * 36
    for r, c in hitam:
        p[r * 6 + c] = BLACK
    for r, c in putih:
        p[r * 6 + c] = WHITE
    return tuple(p)


@pytest.fixture
def nb():
    return build_neighbors()


@pytest.fixture
def circuits():
    return [build_circuit(1), build_circuit(2)]


POS_B = posisi([(1, 0)], [(1, 3)])
POS_M = posisi([(4, 0), (4, 2), (3, 3), (5, 4)], [(1, 1), (2, 2), (1, 4)])


def test_level6_winner():
    assert winner(initial_position()) is None
    assert winner(posisi([(2, 2)], [])) == BLACK
    assert winner(posisi([], [(2, 2)])) == WHITE


def test_level6_perft_kedalaman_0(nb, circuits):
    assert perft(initial_position(), BLACK, 0, nb, circuits) == 1


@pytest.mark.parametrize("depth, expected", [
    (1, 16), (2, 256), (3, 5382), (4, 111122),
])
def test_level6_perft_posisi_awal(nb, circuits, depth, expected):
    assert perft(initial_position(), BLACK, depth, nb, circuits) == expected


@pytest.mark.parametrize("pos, depth, expected", [
    (POS_B, 1, 6), (POS_B, 2, 44), (POS_B, 3, 247),
    (POS_M, 1, 25), (POS_M, 2, 603), (POS_M, 3, 14580),
])
def test_level6_perft_tengah_permainan(nb, circuits, pos, depth, expected):
    assert perft(pos, BLACK, depth, nb, circuits) == expected


def test_level6_perft_permainan_selesai(nb, circuits):
    # Putih sudah habis: tidak ada jalur langkah lagi
    assert perft(posisi([(2, 2)], []), WHITE, 2, nb, circuits) == 0


def test_level6_divide_jumlahnya_sama_dengan_perft(nb, circuits):
    d = divide(initial_position(), BLACK, 3, nb, circuits)
    assert len(d) == 16
    assert sum(d.values()) == 5382
    d = divide(POS_M, BLACK, 2, nb, circuits)
    assert len(d) == 25
    assert sum(d.values()) == 603


def test_level6_random_games_tanpa_crash(nb, circuits):
    rng = random.Random(2026)
    for _ in range(200):
        h = random_game(rng, nb, circuits, max_ply=500)
        assert h["reason"] in ("capture-all", "no-moves", "max-ply")
        assert 0 < h["ply"] <= 500
        akhir = h["final"]
        assert len(akhir) == 36
        assert count(akhir, BLACK) <= 12 and count(akhir, WHITE) <= 12
        if h["reason"] == "capture-all":
            assert h["winner"] in (BLACK, WHITE)
            yang_kalah = WHITE if h["winner"] == BLACK else BLACK
            assert count(akhir, yang_kalah) == 0
        else:
            assert h["winner"] is None
        if h["reason"] == "max-ply":
            assert h["ply"] == 500


def test_level6_random_game_bisa_diulang(nb, circuits):
    a = random_game(random.Random(7), nb, circuits)
    b = random_game(random.Random(7), nb, circuits)
    assert a["ply"] == b["ply"] and a["final"] == b["final"]
