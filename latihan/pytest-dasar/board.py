"""Contoh latihan pytest: fungsi kecil untuk papan 6x6.

Ini hanya contoh untuk belajar pytest, bukan kode proyek Surakarta.
"""

SIZE = 6


def in_board(row, col):
    """True jika (row, col) ada di dalam papan 6x6 (baris dan kolom 0 sampai 5)."""
    return 0 <= row < SIZE and 0 <= col < SIZE
