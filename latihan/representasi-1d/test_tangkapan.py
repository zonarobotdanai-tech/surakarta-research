"""Test Level 5 (tangkapan.py).  Jalankan:  python -m pytest -v -k level5

Kerjakan dulu latihan kertas di SOAL.md sebelum membaca test ini:
beberapa test di bawah adalah kunci jawabannya.
"""

import pytest

from papan import (BLACK, EMPTY, N, WHITE, apply_move, build_neighbors,
                   count, empty_position, initial_position, to_index)
from tangkapan import (LOOP_AFTER, all_captures, all_moves, build_circuit,
                       captures_from, opponent, passes_loop)


def posisi(hitam, putih):
    """Bantuan test: papan kosong + bidak di koordinat (baris, kolom) yang diberikan.
    Sengaja tidak memakai papan.py, supaya test Level 5 hanya menguji tangkapan.py."""
    p = [EMPTY] * 36
    for r, c in hitam:
        p[r * 6 + c] = BLACK
    for r, c in putih:
        p[r * 6 + c] = WHITE
    return tuple(p)


def ix(r, c):
    return r * 6 + c


@pytest.fixture
def circuits():
    return [build_circuit(1), build_circuit(2)]


# ===========================================================================
# Lintasan
# ===========================================================================

def test_level5_opponent():
    assert opponent(BLACK) == WHITE
    assert opponent(WHITE) == BLACK


def test_level5_lintasan_dalam_persis():
    expected = [ix(1, c) for c in range(6)] + [ix(r, 4) for r in range(6)] \
             + [ix(4, c) for c in range(5, -1, -1)] + [ix(r, 1) for r in range(5, -1, -1)]
    assert build_circuit(1) == expected
    assert build_circuit(1)[:6] == [6, 7, 8, 9, 10, 11]


@pytest.mark.parametrize("k", [1, 2])
def test_level5_lintasan_24_entri_20_petak(k):
    c = build_circuit(k)
    assert len(c) == 24
    assert len(set(c)) == 20


def test_level5_petak_yang_muncul_dua_kali():
    def dobel(c):
        return {x for x in c if c.count(x) == 2}
    assert dobel(build_circuit(1)) == {ix(1, 1), ix(1, 4), ix(4, 1), ix(4, 4)}
    assert dobel(build_circuit(2)) == {ix(2, 2), ix(2, 3), ix(3, 2), ix(3, 3)}


def test_level5_lintasan_luar_mulai_baris_2():
    assert build_circuit(2)[:6] == [ix(2, c) for c in range(6)]


def test_level5_pojok_tidak_di_lintasan_mana_pun():
    semua = set(build_circuit(1)) | set(build_circuit(2))
    for pojok in (ix(0, 0), ix(0, 5), ix(5, 0), ix(5, 5)):
        assert pojok not in semua
    assert len(semua) == 32     # 36 petak - 4 pojok


@pytest.mark.parametrize("p, arah, expected", [
    (5, 1, True), (11, 1, True), (23, 1, True), (4, 1, False), (0, 1, False),
    (0, -1, True), (6, -1, True), (18, -1, True), (5, -1, False), (23, -1, False),
])
def test_level5_passes_loop(p, arah, expected):
    assert passes_loop(p, arah) == expected


# ===========================================================================
# Contoh dari pelajaran (lintasan dalam)
# ===========================================================================

def test_level5_contoh_A_tangkapan_di_pojok(circuits):
    pos = posisi([(1, 0)], [(0, 1)])
    assert captures_from(pos, ix(1, 0), circuits) == {(ix(1, 0), ix(0, 1))}


def test_level5_contoh_B_jalan_memutar(circuits):
    pos = posisi([(1, 0)], [(1, 3)])
    assert captures_from(pos, ix(1, 0), circuits) == {(ix(1, 0), ix(1, 3))}


def test_level5_contoh_B_terhalang_bidak_sendiri(circuits):
    pos = posisi([(1, 0), (3, 1)], [(1, 3)])
    assert captures_from(pos, ix(1, 0), circuits) == set()


def test_level5_contoh_C_melintasi_petak_asal(circuits):
    pos = posisi([(1, 1)], [(2, 1)])
    assert captures_from(pos, ix(1, 1), circuits) == {(ix(1, 1), ix(2, 1))}


def test_level5_lintasan_luar(circuits):
    pos = posisi([(2, 0)], [(0, 2)])
    assert captures_from(pos, ix(2, 0), circuits) == {(ix(2, 0), ix(0, 2))}


def test_level5_tetangga_tetap_bisa_ditangkap_lewat_jalan_memutar(circuits):
    # (1,3) dan (2,2) bersebelahan dengan (1,2). Jalan LANGSUNG tidak sah (tanpa loop),
    # tetapi jalan MEMUTAR ke arah sebaliknya melewati loop -> keduanya bisa ditangkap.
    # Telusuri di kertas: lewat lintasan mana masing-masing?
    pos = posisi([(1, 2)], [(1, 3), (2, 2)])
    assert captures_from(pos, ix(1, 2), circuits) == {(ix(1, 2), ix(1, 3)),
                                                      (ix(1, 2), ix(2, 2))}


def test_level5_tanpa_loop_tidak_sah(circuits):
    # Jalan memutar ditutup bidak Hitam sendiri di (1,1) dan (0,2),
    # sehingga yang tersisa hanya jalan langsung tanpa loop -> tidak ada tangkapan.
    pos = posisi([(1, 2), (1, 1), (0, 2)], [(1, 3), (2, 2)])
    assert captures_from(pos, ix(1, 2), circuits) == set()


def test_level5_pojok_tidak_bisa_menangkap(circuits):
    pos = posisi([(0, 0)], [(0, 1), (1, 0), (1, 1)])
    assert captures_from(pos, ix(0, 0), circuits) == set()


def test_level5_petak_kosong(circuits):
    assert captures_from(empty_position(), ix(1, 1), circuits) == set()


def test_level5_tidak_menangkap_bidak_sendiri(circuits):
    pos = posisi([(1, 0), (0, 1)], [])
    assert captures_from(pos, ix(1, 0), circuits) == set()


# ===========================================================================
# Semua langkah
# ===========================================================================

def test_level5_posisi_awal_tanpa_tangkapan(circuits):
    assert all_captures(initial_position(), BLACK, circuits) == []
    assert all_captures(initial_position(), WHITE, circuits) == []


def test_level5_all_moves_posisi_awal(circuits):
    nb = build_neighbors()
    assert len(all_moves(initial_position(), BLACK, nb, circuits)) == 16


@pytest.mark.parametrize("hitam, putih, expected", [
    ([(1, 0)], [(1, 3)], 6),                                       # posisi B
    ([(4, 0), (4, 2), (3, 3), (5, 4)], [(1, 1), (2, 2), (1, 4)], 25),  # posisi M
])
def test_level5_jumlah_langkah_tengah_permainan(circuits, hitam, putih, expected):
    nb = build_neighbors()
    assert len(all_moves(posisi(hitam, putih), BLACK, nb, circuits)) == expected


def test_level5_tangkapan_mengurangi_bidak_lawan(circuits):
    pos = posisi([(1, 0)], [(0, 1)])
    baru = apply_move(pos, ix(1, 0), ix(0, 1))
    assert count(baru, WHITE) == 0
    assert count(baru, BLACK) == 1
