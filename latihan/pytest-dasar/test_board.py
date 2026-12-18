"""Test untuk board.py. Jalankan dari folder ini dengan:  python -m pytest -v"""

import pytest

from board import in_board


# --- Cara 1: beberapa assert dalam satu test -------------------------------

def test_pojok_ada_di_papan():
    assert in_board(0, 0)
    assert in_board(0, 5)
    assert in_board(5, 0)
    assert in_board(5, 5)


def test_di_luar_papan():
    assert not in_board(-1, 0)   # di atas papan
    assert not in_board(0, -1)   # di kiri papan
    assert not in_board(0, 6)    # di kanan papan
    assert not in_board(6, 6)    # di bawah kanan papan


# --- Cara 2: parametrize, satu test dengan banyak data ---------------------
# Setiap baris data dihitung sebagai satu test terpisah.

@pytest.mark.parametrize("row, col, expected", [
    (0, 0, True),    # pojok kiri atas
    (2, 3, True),    # tengah papan
    (5, 5, True),    # pojok kanan bawah
    (-1, 0, False),  # satu baris di atas papan
    (0, 6, False),   # satu kolom di kanan papan
    (6, 0, False),   # satu baris di bawah papan
])
def test_in_board(row, col, expected):
    assert in_board(row, col) == expected
