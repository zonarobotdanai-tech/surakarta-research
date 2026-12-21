#include "surakarta/index.hpp"

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <limits>
#include <stdexcept>

namespace surakarta {

namespace {

struct BinomTable {
    std::array<std::array<std::uint64_t, N + 1>, N + 1> c{};
    BinomTable() {
        for (int n = 0; n <= N; ++n) {
            c[n][0] = 1;
            for (int k = 1; k <= n; ++k) c[n][k] = c[n - 1][k - 1] + c[n - 1][k];
        }
    }
};

const BinomTable& binom_table() {
    static const BinomTable t;
    return t;
}

using Perm = std::array<std::uint8_t, N>;

std::array<Perm, NUM_SYMMETRIES> make_symmetries() {
    constexpr int L = SIZE - 1;
    // (r, c) -> tujuan, urutan sama dengan e4_run.py
    auto f = [](int s, int r, int c) -> std::pair<int, int> {
        switch (s) {
            case 0: return {r, c};            // identitas
            case 1: return {c, L - r};        // putar 90
            case 2: return {L - r, L - c};    // putar 180
            case 3: return {L - c, r};        // putar 270
            case 4: return {r, L - c};        // cermin kiri-kanan
            case 5: return {L - r, c};        // cermin atas-bawah
            case 6: return {c, r};            // cermin diagonal
            default: return {L - c, L - r};   // cermin antidiagonal
        }
    };
    std::array<Perm, NUM_SYMMETRIES> out{};
    for (int s = 0; s < NUM_SYMMETRIES; ++s)
        for (int i = 0; i < N; ++i) {
            auto [r, c] = f(s, i / SIZE, i % SIZE);
            out[s][i] = static_cast<std::uint8_t>(r * SIZE + c);
        }
    return out;
}

}  // namespace

std::uint64_t binom(int n, int k) {
    if (n < 0 || k < 0 || k > n) return 0;
    return binom_table().c[n][k];
}

std::uint64_t rank_subset(const std::uint8_t* cells, int k) {
    std::uint64_t r = 0;
    for (int i = 0; i < k; ++i) r += binom(cells[i], i + 1);   // anggota ke-(i+1): C(c, i+1)
    return r;
}

void unrank_subset(std::uint64_t r, int k, std::uint8_t* out) {
    for (int i = k; i >= 1; --i) {
        int c = i - 1;                                     // C(i-1, i) = 0 <= r selalu
        while (binom(c + 1, i) <= r) ++c;                  // c terbesar dengan C(c, i) <= r
        out[i - 1] = static_cast<std::uint8_t>(c);
        r -= binom(c, i);
    }
}

std::uint64_t class_size(int b, int w) { return binom(N, b) * binom(N - b, w); }

std::uint64_t position_index(const Board& board) {
    std::uint8_t black[N], white[N];
    int b = 0, w = 0;
    for (int i = 0; i < N; ++i) {
        if (board[i] == BLACK) black[b++] = static_cast<std::uint8_t>(i);
        else if (board[i] == WHITE)
            white[w++] = static_cast<std::uint8_t>(i - b);   // compress: kurangi Hitam di depannya
    }
    return rank_subset(black, b) * binom(N - b, w) + rank_subset(white, w);
}

Board index_to_board(std::uint64_t idx, int b, int w) {
    const std::uint64_t width = binom(N - b, w);
    std::uint8_t black[N], white[N];
    unrank_subset(idx / width, b, black);
    unrank_subset(idx % width, w, white);
    Board board = empty_board();
    for (int i = 0; i < b; ++i) board[black[i]] = BLACK;
    // expand: petak bebas ke-j (melewati petak Hitam) untuk setiap nomor padat Putih
    int free_seen = 0, next = 0;
    for (int cell = 0; cell < N && next < w; ++cell) {
        if (board[cell] == BLACK) continue;
        if (free_seen == white[next]) {
            board[cell] = WHITE;
            ++next;
        }
        ++free_seen;
    }
    return board;
}

const std::array<std::array<std::uint8_t, N>, NUM_SYMMETRIES>& symmetries() {
    static const auto s = make_symmetries();
    return s;
}

Board transform(const Board& board, int s) {
    const auto& perm = symmetries()[s];
    Board out = empty_board();
    for (int i = 0; i < N; ++i) out[perm[i]] = board[i];
    return out;
}

std::uint64_t canonical_index(const Board& board) {
    std::uint64_t best = position_index(board);
    for (int s = 1; s < NUM_SYMMETRIES; ++s) best = std::min(best, position_index(transform(board, s)));
    return best;
}

ClassIndex::ClassIndex(int b, int w) : b_(b), w_(w) { enumerate(); }

ClassIndex::ClassIndex(int b, int w, const std::string& cache) : b_(b), w_(w) {
    if (!cache.empty() && std::filesystem::exists(cache)) {
        std::ifstream f(cache, std::ios::binary);
        std::uint64_t n = 0;
        f.read(reinterpret_cast<char*>(&n), sizeof n);
        if (f && std::filesystem::file_size(cache) == sizeof n + 4 * n) {
            reps_.resize(n);
            f.read(reinterpret_cast<char*>(reps_.data()), static_cast<std::streamsize>(4 * n));
            if (f) return;
        }
        reps_.clear();                                     // cache rusak: hitung ulang
    }
    enumerate();
    if (!cache.empty()) {
        const std::string tmp = cache + ".tmp";
        std::ofstream f(tmp, std::ios::binary);
        const std::uint64_t n = reps_.size();
        f.write(reinterpret_cast<const char*>(&n), sizeof n);
        f.write(reinterpret_cast<const char*>(reps_.data()), static_cast<std::streamsize>(4 * n));
        f.close();
        if (f) std::filesystem::rename(tmp, cache);        // tulis lengkap dulu, baru ganti nama
    }
}

void ClassIndex::enumerate() {
    const int b = b_, w = w_;
    const std::uint64_t size = class_size(b, w);
    if (size > std::numeric_limits<std::uint32_t>::max())
        throw std::length_error("kelas terlalu besar untuk indeks 32 bit");
    // Paralel: rentang indeks dibagi menjadi potongan berurutan; hasil tiap potongan
    // sudah urut naik, jadi digabung sesuai urutan potongan.
    const std::uint64_t chunk = 1 << 20;
    const std::int64_t n_chunks = static_cast<std::int64_t>((size + chunk - 1) / chunk);
    std::vector<std::vector<std::uint32_t>> parts(static_cast<std::size_t>(n_chunks));
#pragma omp parallel for schedule(dynamic, 1)
    for (std::int64_t c = 0; c < n_chunks; ++c) {
        const std::uint64_t lo = static_cast<std::uint64_t>(c) * chunk;
        const std::uint64_t hi = std::min(size, lo + chunk);
        auto& out = parts[static_cast<std::size_t>(c)];
        for (std::uint64_t idx = lo; idx < hi; ++idx)
            if (canonical_index(index_to_board(idx, b, w)) == idx)
                out.push_back(static_cast<std::uint32_t>(idx));   // idx adalah wakil
    }
    std::size_t total = 0;
    for (const auto& p : parts) total += p.size();
    reps_.reserve(total);
    for (auto& p : parts) {
        reps_.insert(reps_.end(), p.begin(), p.end());
        std::vector<std::uint32_t>().swap(p);
    }
}

std::uint64_t ClassIndex::rep_id(const Board& board) const {
    const std::uint64_t c = canonical_index(board);
    const auto it = std::lower_bound(reps_.begin(), reps_.end(), static_cast<std::uint32_t>(c));
    if (it == reps_.end() || *it != c) throw std::logic_error("wakil tidak ditemukan");
    return static_cast<std::uint64_t>(it - reps_.begin());
}

}  // namespace surakarta
