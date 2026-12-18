"""Test untuk papan.py.  Jalankan:  python -m pytest -v
Tip: kerjakan satu level sampai hijau semua sebelum lanjut, misalnya
     python -m pytest -v -k level1
"""

import pytest

from papan import (BLACK, EMPTY, N, WHITE, all_normal_moves, apply_move,
                   build_neighbors, count, empty_position, in_board,
                   initial_position, normal_moves, place, to_coord, to_index,
                   to_string)


# ===========================================================================
# Level 1: koordinat <-> indeks
# ===========================================================================

@pytest.mark.parametrize("row, col, i", [
    (0, 0, 0), (0, 5, 5), (1, 0, 6), (2, 3, 15), (5, 0, 30), (5, 5, 35),
])
def test_level1_to_index(row, col, i):
    assert to_index(row, col) == i


@pytest.mark.parametrize("i, coord", [
    (0, (0, 0)), (5, (0, 5)), (6, (1, 0)), (15, (2, 3)), (35, (5, 5)),
])
def test_level1_to_coord(i, coord):
    assert to_coord(i) == coord


def test_level1_bolak_balik_semua_petak():
    # to_coord adalah kebalikan to_index, untuk SEMUA 36 petak
    for i in range(N):
        assert to_index(*to_coord(i)) == i


@pytest.mark.parametrize("row, col, expected", [
    (0, 0, True), (5, 5, True), (2, 3, True),
    (-1, 0, False), (0, -1, False), (6, 0, False), (0, 6, False),
])
def test_level1_in_board(row, col, expected):
    assert in_board(row, col) == expected


# ===========================================================================
# Level 2: membuat posisi
# ===========================================================================

def test_level2_posisi_kosong():
    pos = empty_position()
    assert isinstance(pos, tuple)
    assert len(pos) == 36
    assert count(pos, EMPTY) == 36


def test_level2_posisi_awal():
    pos = initial_position()
    assert isinstance(pos, tuple)
    assert len(pos) == 36
    assert count(pos, WHITE) == 12
    assert count(pos, BLACK) == 12
    assert count(pos, EMPTY) == 12
    assert all(pos[i] == WHITE for i in range(0, 12))    # baris 0-1
    assert all(pos[i] == EMPTY for i in range(12, 24))   # baris 2-3
    assert all(pos[i] == BLACK for i in range(24, 36))   # baris 4-5


def test_level2_to_string():
    expected = "\n".join([
        "W W W W W W",
        "W W W W W W",
        ". . . . . .",
        ". . . . . .",
        "B B B B B B",
        "B B B B B B",
    ])
    assert to_string(initial_position()) == expected


def test_level2_posisi_bisa_jadi_key_dictionary():
    # Inilah alasan memakai tuple: posisi bisa disimpan di dict / set
    database = {initial_position(): "posisi awal"}
    assert database[initial_position()] == "posisi awal"
    assert initial_position() in {initial_position()}


# ===========================================================================
# Level 3: copy-make
# ===========================================================================

def test_level3_place_membuat_posisi_baru():
    lama = empty_position()
    baru = place(lama, 14, BLACK)
    assert baru[14] == BLACK
    assert lama[14] == EMPTY          # posisi lama TIDAK berubah
    assert isinstance(baru, tuple)


def test_level3_apply_move_langkah_biasa():
    lama = place(empty_position(), 14, BLACK)
    baru = apply_move(lama, 14, 15)
    assert baru[14] == EMPTY
    assert baru[15] == BLACK
    assert lama[14] == BLACK and lama[15] == EMPTY    # lama tetap utuh
    assert isinstance(baru, tuple)


def test_level3_apply_move_menimpa_bidak_lawan():
    pos = place(place(empty_position(), 14, BLACK), 20, WHITE)
    baru = apply_move(pos, 14, 20)
    assert baru[20] == BLACK
    assert count(baru, WHITE) == 0
    assert count(baru, BLACK) == 1


def test_level3_jumlah_bidak_tetap_setelah_langkah_biasa():
    pos = initial_position()
    baru = apply_move(pos, 24, 18)   # Hitam dari baris 4 ke baris 3
    assert count(baru, BLACK) == 12
    assert count(baru, WHITE) == 12


# ===========================================================================
# Level 4: tetangga dan langkah biasa
# ===========================================================================

def test_level4_tetangga_jawaban_latihan_anda():
    nb = build_neighbors()
    assert nb[0] == [1, 6, 7]                          # pojok
    assert nb[3] == [2, 4, 8, 9, 10]                   # tepi atas
    assert nb[14] == [7, 8, 9, 13, 15, 19, 20, 21]     # tengah


def test_level4_jumlah_tetangga_pojok_tepi_tengah():
    nb = build_neighbors()
    assert len(nb) == 36
    jumlah = sorted(len(x) for x in nb)
    assert jumlah.count(3) == 4     # 4 pojok
    assert jumlah.count(5) == 16    # 16 petak tepi
    assert jumlah.count(8) == 16    # 16 petak dalam
    assert sum(jumlah) == 220


def test_level4_tetangga_simetris():
    # jika a tetangga b, maka b tetangga a
    nb = build_neighbors()
    for a in range(N):
        for b in nb[a]:
            assert a in nb[b]


def test_level4_tidak_ada_lompat_baris():
    # petak 5 (ujung kanan baris 0) BUKAN tetangga petak 6 (ujung kiri baris 1)
    nb = build_neighbors()
    assert 6 not in nb[5]
    assert 5 not in nb[6]


def test_level4_normal_moves_papan_kosong():
    nb = build_neighbors()
    pos = place(empty_position(), 14, BLACK)
    assert normal_moves(pos, 14, nb) == [7, 8, 9, 13, 15, 19, 20, 21]
    pos = place(empty_position(), 0, BLACK)
    assert normal_moves(pos, 0, nb) == [1, 6, 7]


def test_level4_normal_moves_petak_kosong():
    nb = build_neighbors()
    assert normal_moves(empty_position(), 14, nb) == []


def test_level4_normal_moves_terhalang():
    nb = build_neighbors()
    pos = place(place(empty_position(), 0, BLACK), 1, WHITE)
    assert normal_moves(pos, 0, nb) == [6, 7]   # petak 1 terisi, tidak bisa


def test_level4_langkah_biasa_posisi_awal():
    # Hitung dulu di kertas sebelum menjalankan test ini!
    nb = build_neighbors()
    pos = initial_position()
    hitam = all_normal_moves(pos, BLACK, nb)
    putih = all_normal_moves(pos, WHITE, nb)
    assert len(hitam) == 16
    assert len(putih) == 16
    assert (24, 18) in hitam and (24, 19) in hitam
    assert (25, 18) in hitam and (25, 19) in hitam and (25, 20) in hitam
    assert all(frm >= 24 for frm, to in hitam)   # baris 5 terhalang, hanya baris 4 yang bisa jalan
