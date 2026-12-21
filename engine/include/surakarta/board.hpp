// Surakarta 6x6: papan, generator langkah, perft (E3.1).
//
// Aturan dan penomoran SAMA dengan implementasi Python acuan di
// latihan/representasi-1d (papan.py, tangkapan.py, perft.py):
//   - petak 0..35, indeks = baris * 6 + kolom
//   - langkah biasa: satu petak ke 8 arah, ke petak kosong
//   - tangkapan: menyusuri lintasan dalam (k=1) atau luar (k=2), melewati
//     minimal satu loop, berhenti di bidak pertama; petak asal dianggap kosong
//   - permainan selesai jika salah satu pihak tidak punya bidak
#pragma once

#include <array>
#include <cstdint>
#include <string>
#include <vector>

namespace surakarta {

constexpr int SIZE = 6;
constexpr int N = SIZE * SIZE;      // 36 petak
constexpr int CIRCUIT_LEN = 24;     // 4 garis x 6 petak per lintasan

enum Piece : std::uint8_t { EMPTY = 0, BLACK = 1, WHITE = 2 };

inline Piece opponent(Piece p) { return p == BLACK ? WHITE : BLACK; }

using Board = std::array<std::uint8_t, N>;

struct Move {
    std::uint8_t from;
    std::uint8_t to;
    bool operator==(const Move& o) const { return from == o.from && to == o.to; }
    bool operator<(const Move& o) const {
        return from != o.from ? from < o.from : to < o.to;
    }
};

// Tabel tetap, dihitung sekali (seperti NEIGHBORS dan build_circuit di Python).
struct Tables {
    std::array<std::vector<std::uint8_t>, N> neighbors;             // urut kecil -> besar
    std::array<std::array<std::uint8_t, CIRCUIT_LEN>, 2> circuits;  // [0] dalam, [1] luar
    // Untuk setiap petak: semua (lintasan, posisi) tempat petak itu muncul.
    // Petak persilangan muncul dua kali di lintasannya.
    std::array<std::vector<std::pair<std::uint8_t, std::uint8_t>>, N> occurrences;
};

const Tables& tables();

// Posisi dalam daftar lintasan (0..23) yang diikuti loop: 5, 11, 17, 23.
inline bool loop_after(int p) { return p % 6 == 5; }

// Apakah satu langkah dari posisi p ke arah dir (+1 / -1) melewati loop.
inline bool passes_loop(int p, int dir) {
    return dir == 1 ? loop_after(p) : loop_after((p + CIRCUIT_LEN - 1) % CIRCUIT_LEN);
}

Board empty_board();
Board initial_board();                 // Putih baris 0-1, Hitam baris 4-5
int count(const Board& b, Piece p);
Piece winner(const Board& b);          // EMPTY jika belum selesai

// Langkah biasa milik `player`, urut (from, to).
void normal_moves(const Board& b, Piece player, std::vector<Move>& out);
// Tangkapan milik `player`, urut (from, to), tanpa duplikat.
void capture_moves(const Board& b, Piece player, std::vector<Move>& out);
// Semua langkah sah: langkah biasa lalu tangkapan (sama dengan all_moves di Python).
std::vector<Move> legal_moves(const Board& b, Piece player);

Board apply_move(const Board& b, Move m);

// Jumlah jalur langkah sepanjang `depth` ply (0 jika permainan sudah selesai).
std::uint64_t perft(const Board& b, Piece player, int depth);

// Teks 36 karakter ".BW" (baris 0 dulu) <-> papan.
std::string to_compact(const Board& b);
Board from_compact(const std::string& s);
std::string to_string(const Board& b);   // 6 baris, seperti papan.to_string

}  // namespace surakarta
