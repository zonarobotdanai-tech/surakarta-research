"""Test Level 8 (database.py).  Jalankan:  python -m pytest -v -k level8

Database diperiksa dengan tiga cara yang TIDAK bergantung pada cara ia dibangun:
  1. Uji konsistensi (RESEARCH_BRIEF bagian K1): setiap label harus cocok
     dengan label anak-anaknya.
  2. Simetri warna: kelas 2 vs 1 dan 1 vs 2 harus berisi nilai yang sama
     setelah warna ditukar.
  3. Search maju (minimax dengan memo) dari SETIAP keadaan, dibandingkan
     dengan nilai dan jarak di database.
"""

import pytest

from database import DRAW, LOSS, WIN, build_all, lookup
from indexing import class_size, state_from_index
from papan import BLACK, EMPTY, WHITE, apply_move, build_neighbors, count
from tangkapan import all_moves, build_circuit, opponent

NB = build_neighbors()
CIRCUITS = [build_circuit(1), build_circuit(2)]


@pytest.fixture(scope="module")
def dbs():
    # Dibangun sekali untuk semua test di file ini (sekitar 3 detik).
    return build_all(3)


def posisi(hitam, putih):
    p = [EMPTY] * 36
    for r, c in hitam:
        p[r * 6 + c] = BLACK
    for r, c in putih:
        p[r * 6 + c] = WHITE
    return tuple(p)


def tukar_warna(pos):
    swap = {EMPTY: EMPTY, BLACK: WHITE, WHITE: BLACK}
    return tuple(swap[x] for x in pos)


def semua_keadaan(b, w):
    for s in range(2 * class_size(b, w)):
        yield state_from_index(s, b, w)


def nilai_anak(dbs, pos, player):
    """Nilai setiap anak, dilihat dari lawan (yang giliran sesudah langkah)."""
    enemy = opponent(player)
    return [lookup(dbs, apply_move(pos, f, t), enemy)
            for f, t in all_moves(pos, player, NB, CIRCUITS)]


# ===========================================================================
# Ukuran dan hasil ringkas
# ===========================================================================

def test_level8_kelas_yang_dibangun(dbs):
    assert set(dbs) == {(1, 1), (1, 2), (2, 1)}
    for (b, w), (values, dists) in dbs.items():
        assert len(values) == len(dists) == 2 * class_size(b, w)


def test_level8_contoh_posisi(dbs):
    # Contoh B dari Level 5: Hitam (1,0) bisa menangkap Putih (1,3) lewat loop.
    pos = posisi([(1, 0)], [(1, 3)])
    assert lookup(dbs, pos, BLACK) == (WIN, 1)
    # Bidak di pojok tidak bisa menangkap dan tidak bisa ditangkap. Dengan
    # 1 vs 1 dan keduanya di pojok, tidak ada yang bisa langsung menang.
    pos = posisi([(0, 0)], [(5, 5)])
    v, d = lookup(dbs, pos, BLACK)
    assert v != WIN or d > 1


def test_level8_simpan_dan_muat(dbs, tmp_path):
    from database import load_all, save_all
    save_all(dbs, str(tmp_path))
    dimuat = load_all(str(tmp_path), 3)
    assert set(dimuat) == set(dbs)
    for key, (values, dists) in dbs.items():
        assert dimuat[key][0] == bytearray(values)
        assert list(dimuat[key][1]) == list(dists)


# ===========================================================================
# 1. Uji konsistensi
# ===========================================================================

@pytest.mark.parametrize("b, w", [(1, 1), (2, 1), (1, 2)])
def test_level8_konsistensi(dbs, b, w):
    for pos, player in semua_keadaan(b, w):
        v, d = lookup(dbs, pos, player)
        anak = nilai_anak(dbs, pos, player)
        if v == WIN:
            # MENANG-d: ada anak KALAH-(d-1), dan tidak ada anak KALAH yang lebih cepat.
            kalah = [dd for vv, dd in anak if vv == LOSS]
            assert kalah and min(kalah) == d - 1
        elif v == LOSS:
            # KALAH-d: SEMUA anak MENANG bagi lawan, yang terjauh MENANG-(d-1).
            assert anak and all(vv == WIN for vv, _ in anak)
            assert max(dd for _, dd in anak) == d - 1
        else:
            # SERI: tidak ada anak KALAH (kalau ada, posisi ini menang), dan
            # (ada anak SERI atau tidak ada langkah sama sekali).
            assert d == 0
            assert all(vv != LOSS for vv, _ in anak)
            assert not anak or any(vv == DRAW for vv, _ in anak)


# ===========================================================================
# 2. Simetri warna
# ===========================================================================

def test_level8_simetri_warna(dbs):
    for pos, player in semua_keadaan(2, 1):
        assert lookup(dbs, pos, player) == \
               lookup(dbs, tukar_warna(pos), opponent(player))


# ===========================================================================
# 3. Search maju (minimax dengan memo), dibandingkan dengan database
# ===========================================================================

class Search:
    """Minimax biasa dengan memo. Tidak memakai database sama sekali.
    win(pos, player, d)  = pemain giliran bisa memaksa menang dalam <= d ply
    loss(pos, player, d) = lawan bisa memaksa menang dalam <= d ply, apa pun
                           yang dimainkan pemain giliran"""

    def __init__(self):
        self.memo_win = {}
        self.memo_loss = {}

    def win(self, pos, player, d):
        if d <= 0:
            return False
        key = (pos, player, d)
        if key not in self.memo_win:
            enemy = opponent(player)
            hasil = False
            for f, t in all_moves(pos, player, NB, CIRCUITS):
                child = apply_move(pos, f, t)
                if count(child, enemy) == 0 or self.loss(child, enemy, d - 1):
                    hasil = True
                    break
            self.memo_win[key] = hasil
        return self.memo_win[key]

    def loss(self, pos, player, d):
        if d <= 0:
            return False
        key = (pos, player, d)
        if key not in self.memo_loss:
            enemy = opponent(player)
            moves = all_moves(pos, player, NB, CIRCUITS)
            hasil = bool(moves)        # tanpa langkah = SERI, bukan kalah
            for f, t in moves:
                child = apply_move(pos, f, t)
                if count(child, enemy) == 0 or not self.win(child, enemy, d - 1):
                    hasil = False
                    break
            self.memo_loss[key] = hasil
        return self.memo_loss[key]


@pytest.mark.parametrize("b, w", [(1, 1), (2, 1)])
def test_level8_cocok_dengan_search_maju(dbs, b, w):
    search = Search()
    batas = 12          # jauh di atas jarak terjauh di kelas ini (7 ply)
    for pos, player in semua_keadaan(b, w):
        v, d = lookup(dbs, pos, player)
        if v == WIN:
            assert search.win(pos, player, d)              # menang dalam d ply...
            assert not search.win(pos, player, d - 1)      # ...dan tidak lebih cepat
        elif v == LOSS:
            assert search.loss(pos, player, d)             # kalah dalam d ply...
            assert not search.loss(pos, player, d - 1)     # ...dan tidak lebih cepat
        else:
            assert not search.win(pos, player, batas)      # tidak ada kemenangan
            assert not search.loss(pos, player, batas)     # dan tidak ada kekalahan
