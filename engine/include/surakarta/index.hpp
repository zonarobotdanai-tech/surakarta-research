// Indexing posisi (E3.2).
//
// Indeks penuh: sama persis dengan latihan/representasi-1d/indexing.py
//   rank colex himpunan petak:  sum C(c_i, i)  untuk c_1 < ... < c_k
//   indeks posisi = rank_Hitam * C(36-b, w) + rank_Putih (Putih dipadatkan tanpa petak Hitam)
//   indeks keadaan = 2 * indeks posisi + giliran (0 Hitam, 1 Putih)
//
// Indeks simetri: 8 simetri persegi berlaku (E4-run01). Wakil sebuah posisi adalah
// transformasi dengan indeks penuh terkecil. Setiap kelas menyimpan daftar terurut
// indeks wakil; nomor padat posisi = urutan wakilnya di daftar itu.
#pragma once

#include <array>
#include <cstdint>
#include <string>
#include <vector>

#include "surakarta/board.hpp"

namespace surakarta {

constexpr int NUM_SYMMETRIES = 8;

// C(n, k) untuk 0 <= n, k <= 36 (0 jika k > n), dari segitiga Pascal.
std::uint64_t binom(int n, int k);

// Rank colex dari k petak yang SUDAH urut naik.
std::uint64_t rank_subset(const std::uint8_t* cells, int k);
// Kebalikannya: tulis k petak urut naik ke `out`.
void unrank_subset(std::uint64_t r, int k, std::uint8_t* out);

std::uint64_t class_size(int b, int w);              // banyaknya posisi (tanpa giliran)
std::uint64_t position_index(const Board& board);    // b dan w dibaca dari papan
Board index_to_board(std::uint64_t idx, int b, int w);
inline std::uint64_t state_index(const Board& board, Piece player) {
    return 2 * position_index(board) + (player == BLACK ? 0 : 1);
}

// Permutasi petak untuk simetri ke-s (0 = identitas). perm[i] = tujuan petak i.
const std::array<std::array<std::uint8_t, N>, NUM_SYMMETRIES>& symmetries();
Board transform(const Board& board, int s);
// Indeks penuh terkecil di antara 8 transformasi.
std::uint64_t canonical_index(const Board& board);

// Tabel wakil satu kelas materi.
class ClassIndex {
public:
    ClassIndex(int b, int w);                         // enumerasi semua posisi kelas
    // Sama, tetapi memakai file cache jika ada (dan menulisnya jika belum ada).
    // Format: uint64 jumlah wakil, lalu indeks penuh wakil sebagai uint32 (little-endian).
    ClassIndex(int b, int w, const std::string& cache);
    int black() const { return b_; }
    int white() const { return w_; }
    std::uint64_t positions() const { return reps_.size(); }     // wakil (tanpa giliran)
    std::uint64_t states() const { return 2 * reps_.size(); }    // wakil x giliran
    // Nomor padat 0..positions()-1 untuk posisi kelas ini (sama untuk 8 transformasinya).
    std::uint64_t rep_id(const Board& board) const;
    std::uint64_t state_id(const Board& board, Piece player) const {
        return 2 * rep_id(board) + (player == BLACK ? 0 : 1);
    }
    Board rep_board(std::uint64_t id) const { return index_to_board(reps_[id], b_, w_); }

private:
    void enumerate();
    int b_, w_;
    std::vector<std::uint32_t> reps_;                 // indeks penuh wakil, urut naik
};

}  // namespace surakarta
