"""Test Level 7 (indexing.py).  Jalankan:  python -m pytest -v -k level7

Kerjakan dulu latihan kertas Level 7 di SOAL.md: beberapa test di bawah
adalah kunci jawabannya.
"""

import itertools
import math

import pytest

from indexing import (binom, build_binomial, class_size, compress, expand,
                      index_to_position, position_index, rank_subset,
                      squares_of, state_from_index, state_index, unrank_subset)
from papan import BLACK, EMPTY, N, WHITE


def posisi_dari_petak(hitam, putih):
    """Bantuan test: tuple 36 petak dari daftar indeks petak Hitam dan Putih."""
    p = [EMPTY] * N
    for i in hitam:
        p[i] = BLACK
    for i in putih:
        p[i] = WHITE
    return tuple(p)


def semua_posisi(b, w):
    """Bantuan test: semua posisi dengan b Hitam dan w Putih (cara lambat tapi jelas)."""
    for hitam in itertools.combinations(range(N), b):
        sisa = [i for i in range(N) if i not in hitam]
        for putih in itertools.combinations(sisa, w):
            yield posisi_dari_petak(hitam, putih)


# ===========================================================================
# Level 7a: segitiga Pascal
# ===========================================================================

def test_level7_binomial_sama_dengan_math_comb():
    t = build_binomial(N)
    for n in range(N + 1):
        for k in range(n + 1):
            assert t[n][k] == math.comb(n, k)


def test_level7_binomial_nol_jika_k_lebih_besar():
    t = build_binomial(10)
    assert len(t) == 11 and all(len(row) == 11 for row in t)
    assert t[3][5] == 0
    assert t[0][0] == 1


def test_level7_binom_nilai_penting():
    assert binom(36, 3) == 7140
    assert binom(12, 3) == 220
    assert binom(7, 2) == 21
    assert binom(2, 5) == 0


# ===========================================================================
# Level 7b: rank dan unrank
# ===========================================================================

@pytest.mark.parametrize("squares, r", [
    ((), 0), ((0,), 0), ((5,), 5),
    ((0, 1), 0), ((0, 2), 1), ((1, 2), 2), ((0, 3), 3), ((1, 3), 4), ((2, 3), 5),
    ((3, 7, 12), 244), ((0, 1, 5), 10), ((2, 4, 6), 28),
])
def test_level7_rank_contoh(squares, r):
    assert rank_subset(squares) == r


def test_level7_rank_tidak_peduli_urutan_input():
    assert rank_subset((12, 3, 7)) == rank_subset((3, 7, 12)) == 244


@pytest.mark.parametrize("r, k, squares", [
    (244, 3, (3, 7, 12)), (4, 2, (1, 3)), (10, 3, (0, 1, 5)), (28, 3, (2, 4, 6)), (0, 3, (0, 1, 2)),
    (0, 0, ()),
])
def test_level7_unrank_contoh(r, k, squares):
    assert unrank_subset(r, k) == squares


@pytest.mark.parametrize("n, k", [(6, 2), (8, 3), (10, 4)])
def test_level7_rank_padat_tanpa_celah(n, k):
    # Semua himpunan k petak dari 0..n-1 mendapat nomor 0..C(n,k)-1, masing-masing tepat sekali.
    ranks = sorted(rank_subset(s) for s in itertools.combinations(range(n), k))
    assert ranks == list(range(math.comb(n, k)))


def test_level7_urutan_colex():
    # Colex: bandingkan petak TERBESAR dulu (seperti membaca tuple dari kanan).
    subsets = list(itertools.combinations(range(7), 3))
    by_rank = sorted(subsets, key=rank_subset)
    assert by_rank == sorted(subsets, key=lambda s: s[::-1])


@pytest.mark.parametrize("k", [0, 1, 2, 3, 4])
def test_level7_bolak_balik_subset(k):
    for s in itertools.combinations(range(12), k):
        assert unrank_subset(rank_subset(s), k) == s


def test_level7_unrank_rank_terbesar_di_papan():
    terbesar = binom(36, 4) - 1
    assert unrank_subset(terbesar, 4) == (32, 33, 34, 35)


# ===========================================================================
# Level 7c: memadatkan nomor petak
# ===========================================================================

def test_level7_squares_of():
    pos = posisi_dari_petak([12, 3, 7], [20])
    assert squares_of(pos, BLACK) == (3, 7, 12)
    assert squares_of(pos, WHITE) == (20,)
    assert len(squares_of(pos, EMPTY)) == 32


@pytest.mark.parametrize("sq, blocked, baru", [
    (12, (3, 7), 10), (0, (3, 7), 0), (5, (3, 7), 4), (35, (3, 7), 33), (2, (), 2),
])
def test_level7_compress_expand(sq, blocked, baru):
    assert compress(sq, blocked) == baru
    assert expand(baru, blocked) == sq


def test_level7_compress_padat():
    blocked = (0, 14, 35)
    baru = [compress(sq, blocked) for sq in range(N) if sq not in blocked]
    assert baru == list(range(N - len(blocked)))


# ===========================================================================
# Level 7d: indeks posisi lengkap
# ===========================================================================

@pytest.mark.parametrize("b, w, size", [
    (1, 0, 36), (1, 1, 1260), (2, 1, 21420), (2, 2, 353430), (3, 3, 38955840),
])
def test_level7_class_size(b, w, size):
    assert class_size(b, w) == size


def test_level7_position_index_contoh():
    assert position_index(posisi_dari_petak([0, 1], [2])) == 0
    assert position_index(posisi_dari_petak([3, 7], [12])) == 826
    assert position_index(posisi_dari_petak([34, 35], [33])) == class_size(2, 1) - 1


def test_level7_index_to_position_contoh():
    assert index_to_position(826, 2, 1) == posisi_dari_petak([3, 7], [12])


@pytest.mark.parametrize("b, w", [(1, 1), (2, 1), (1, 2)])
def test_level7_semua_posisi_kelas_kecil(b, w):
    # Bijektif: setiap posisi mendapat nomor berbeda, semua nomor 0..size-1 terpakai,
    # dan index_to_position mengembalikan posisi yang sama.
    size = class_size(b, w)
    seen = [False] * size
    for pos in semua_posisi(b, w):
        i = position_index(pos)
        assert 0 <= i < size
        assert not seen[i], f"nomor {i} dipakai dua kali"
        seen[i] = True
        assert index_to_position(i, b, w) == pos
    assert all(seen)


def test_level7_state_index():
    pos = posisi_dari_petak([3, 7], [12])
    assert state_index(pos, BLACK) == 2 * 826
    assert state_index(pos, WHITE) == 2 * 826 + 1
    assert state_from_index(2 * 826 + 1, 2, 1) == (pos, WHITE)
    assert state_from_index(2 * 826, 2, 1) == (pos, BLACK)


def test_level7_posisi_awal_kelas_12_vs_12():
    # Kelas sebesar ini tidak mungkin dienumerasi, tapi indeksnya tetap bisa dihitung.
    from papan import initial_position
    pos = initial_position()
    i = position_index(pos)
    assert 0 <= i < class_size(12, 12)
    assert index_to_position(i, 12, 12) == pos
