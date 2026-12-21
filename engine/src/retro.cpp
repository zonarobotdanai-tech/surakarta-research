#include "surakarta/retro.hpp"

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <fstream>
#include <stdexcept>

#ifdef _OPENMP
#include <omp.h>
#endif

namespace surakarta {

namespace {

constexpr std::uint16_t NONE = 0xFFFF;

Piece turn_of(std::uint64_t state) { return (state & 1) ? WHITE : BLACK; }

// Gabung vektor per-thread lalu urutkan + buang duplikat.
std::vector<std::uint32_t> merge_unique(std::vector<std::vector<std::uint32_t>>& parts) {
    std::vector<std::uint32_t> out;
    for (auto& p : parts) out.insert(out.end(), p.begin(), p.end());
    std::sort(out.begin(), out.end());
    out.erase(std::unique(out.begin(), out.end()), out.end());
    return out;
}

int num_threads() {
#ifdef _OPENMP
    return omp_get_max_threads();
#else
    return 1;
#endif
}

int thread_id() {
#ifdef _OPENMP
    return omp_get_thread_num();
#else
    return 0;
#endif
}

}  // namespace

std::pair<Value, int> Tablebase::lookup(const Board& board, Piece player) const {
    if (count(board, player) == 0) return {LOSS, 0};          // semua bidaknya sudah habis
    const ClassDB& db = at(count(board, BLACK), count(board, WHITE));
    const std::uint64_t s = db.index.state_id(board, player);
    return {static_cast<Value>(db.value[s]), db.dist[s]};
}

std::pair<Value, int> Tablebase::recompute(const Board& board, Piece player) const {
    const Piece enemy = opponent(player);
    const std::vector<Move> moves = legal_moves(board, player);
    int best_loss = -1;      // jarak LOSS terkecil di antara anak
    int worst_win = -1;      // jarak WIN terbesar di antara anak
    bool all_win = !moves.empty();
    for (const Move& m : moves) {
        auto [v, d] = lookup(apply_move(board, m), enemy);
        if (v == LOSS) best_loss = best_loss < 0 ? d : std::min(best_loss, d);
        else if (v == WIN) worst_win = std::max(worst_win, d);
        else all_win = false;
    }
    if (best_loss >= 0) return {WIN, best_loss + 1};
    if (all_win) return {LOSS, worst_win + 1};
    return {DRAW, 0};
}

BuildStats Tablebase::build_class(int b, int w, bool verbose) {
    const auto t0 = std::chrono::steady_clock::now();
    auto& slot = dbs_[{b, w}];
    slot = std::make_unique<ClassDB>(b, w);
    ClassDB& db = *slot;
    const std::uint64_t n_states = db.index.states();
    if (n_states > 0xFFFFFFFFull) throw std::length_error("terlalu banyak keadaan");
    const int T = num_threads();

    // 1. Benih dari tangkapan (anak di kelas lebih kecil, nilainya sudah pasti).
    //    win_layer : 1 + jarak LOSS terkecil lewat tangkapan
    //    loss_layer: 1 + jarak WIN terbesar lewat tangkapan, jika SEMUA tangkapan
    //                menuju WIN (tanpa tangkapan: tidak ada benih KALAH)
    std::vector<std::uint16_t> win_layer(n_states, NONE), loss_layer(n_states, NONE);
#pragma omp parallel for schedule(dynamic, 4096)
    for (std::int64_t r = 0; r < static_cast<std::int64_t>(db.index.positions()); ++r) {
        const Board board = db.index.rep_board(static_cast<std::uint64_t>(r));
        std::vector<Move> caps;
        for (int t = 0; t < 2; ++t) {
            const Piece player = t ? WHITE : BLACK, enemy = opponent(player);
            caps.clear();
            capture_moves(board, player, caps);
            if (caps.empty()) continue;
            int best_loss = -1, worst_win = -1;
            bool all_win = true;
            for (const Move& m : caps) {
                auto [v, d] = lookup(apply_move(board, m), enemy);
                if (v == LOSS) best_loss = best_loss < 0 ? d : std::min(best_loss, d);
                else if (v == WIN) worst_win = std::max(worst_win, d);
                else all_win = false;
            }
            const std::uint64_t s = 2 * static_cast<std::uint64_t>(r) + t;
            if (best_loss >= 0) win_layer[s] = static_cast<std::uint16_t>(best_loss + 1);
            else if (all_win) loss_layer[s] = static_cast<std::uint16_t>(worst_win + 1);
        }
    }
    int max_seed = 0;
    std::vector<std::vector<std::uint32_t>> win_seed(1), loss_seed(1);
    auto bucket = [](std::vector<std::vector<std::uint32_t>>& v, int n, std::uint32_t s) {
        if (static_cast<int>(v.size()) <= n) v.resize(n + 1);
        v[n].push_back(s);
    };
    for (std::uint64_t s = 0; s < n_states; ++s) {
        if (win_layer[s] != NONE) bucket(win_seed, win_layer[s], static_cast<std::uint32_t>(s));
        if (loss_layer[s] != NONE) bucket(loss_seed, loss_layer[s], static_cast<std::uint32_t>(s));
        if (win_layer[s] != NONE) max_seed = std::max<int>(max_seed, win_layer[s]);
        if (loss_layer[s] != NONE) max_seed = std::max<int>(max_seed, loss_layer[s]);
    }
    std::vector<std::uint16_t>().swap(win_layer);
    std::vector<std::uint16_t>().swap(loss_layer);

    // Pendahulu satu keadaan: pemain sebelumnya (lawan dari yang giliran) baru saja
    // melakukan langkah biasa; balik langkah itu (bidak mundur satu petak ke petak kosong).
    const auto& nb = tables().neighbors;
    auto predecessors = [&](const std::vector<std::uint32_t>& states) {
        std::vector<std::vector<std::uint32_t>> parts(T);
#pragma omp parallel for schedule(dynamic, 1024)
        for (std::int64_t k = 0; k < static_cast<std::int64_t>(states.size()); ++k) {
            const std::uint32_t s = states[k];
            const Piece prev = opponent(turn_of(s));
            Board board = db.index.rep_board(s >> 1);
            auto& out = parts[thread_id()];
            for (int i = 0; i < N; ++i) {
                if (board[i] != prev) continue;
                for (std::uint8_t j : nb[i]) {
                    if (board[j] != EMPTY) continue;
                    board[i] = EMPTY;
                    board[j] = prev;                       // sebelum langkah j -> i
                    out.push_back(static_cast<std::uint32_t>(db.index.state_id(board, prev)));
                    board[j] = EMPTY;
                    board[i] = prev;
                }
            }
        }
        return merge_unique(parts);
    };

    // 2. Lapis demi lapis. dist == 0 berarti "belum berlabel".
    std::vector<std::uint32_t> prev_win, prev_loss;
    int n = 1;
    for (;; ++n) {
        // MENANG-n: pendahulu keadaan KALAH-(n-1), plus benih tangkapan.
        std::vector<std::uint32_t> cand = predecessors(prev_loss);
        if (n < static_cast<int>(win_seed.size()))
            cand.insert(cand.end(), win_seed[n].begin(), win_seed[n].end());
        std::vector<std::uint32_t> new_win;
        for (std::uint32_t s : cand)
            if (db.dist[s] == 0) {
                db.value[s] = WIN;
                db.dist[s] = static_cast<std::uint16_t>(n);
                new_win.push_back(s);
            }

        // KALAH-n: pendahulu keadaan MENANG-(n-1), plus benih; dicek maju.
        cand = predecessors(prev_win);
        if (n < static_cast<int>(loss_seed.size()))
            cand.insert(cand.end(), loss_seed[n].begin(), loss_seed[n].end());
        std::sort(cand.begin(), cand.end());
        cand.erase(std::unique(cand.begin(), cand.end()), cand.end());
        std::vector<std::uint8_t> is_loss(cand.size(), 0);
#pragma omp parallel for schedule(dynamic, 1024)
        for (std::int64_t k = 0; k < static_cast<std::int64_t>(cand.size()); ++k) {
            const std::uint32_t s = cand[k];
            if (db.dist[s] != 0) continue;
            // anak berlabel di lapis ini (MENANG-n) atau belum berlabel -> bukan KALAH-n
            auto [v, d] = recompute(db.index.rep_board(s >> 1), turn_of(s));
            if (v == LOSS && d == n) is_loss[k] = 1;
        }
        std::vector<std::uint32_t> new_loss;
        for (std::size_t k = 0; k < cand.size(); ++k)
            if (is_loss[k]) {
                db.value[cand[k]] = LOSS;
                db.dist[cand[k]] = static_cast<std::uint16_t>(n);
                new_loss.push_back(cand[k]);
            }

        if (verbose && (!new_win.empty() || !new_loss.empty())) {
            std::printf("  %dv%d lapis %3d: %10zu MENANG, %10zu KALAH\n", b, w, n,
                        new_win.size(), new_loss.size());
            std::fflush(stdout);
        }
        if (new_win.empty() && new_loss.empty() && n > max_seed) break;
        prev_win.swap(new_win);
        prev_loss.swap(new_loss);
    }

    BuildStats st;
    st.layers = n - 1;
    st.seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return st;
}

void Tablebase::save(const std::string& folder) const {
    for (const auto& [key, db] : dbs_) {
        const std::string path = folder + "/" + std::to_string(key.first) + "v" +
                                 std::to_string(key.second) + ".bin";
        std::ofstream f(path, std::ios::binary);
        f.write(reinterpret_cast<const char*>(db->value.data()),
                static_cast<std::streamsize>(db->value.size()));
        for (std::uint16_t d : db->dist) {
            const char le[2] = {static_cast<char>(d & 0xFF), static_cast<char>(d >> 8)};
            f.write(le, 2);
        }
        if (!f) throw std::runtime_error("gagal menulis " + path);
    }
}

void Tablebase::load(const std::string& folder, int max_pieces) {
    for (int total = 2; total <= max_pieces; ++total)
        for (int b = 1; b < total; ++b) {
            const int w = total - b;
            const std::string path =
                folder + "/" + std::to_string(b) + "v" + std::to_string(w) + ".bin";
            auto db = std::make_unique<ClassDB>(b, w);
            std::ifstream f(path, std::ios::binary);
            f.read(reinterpret_cast<char*>(db->value.data()),
                   static_cast<std::streamsize>(db->value.size()));
            std::vector<unsigned char> raw(2 * db->dist.size());
            f.read(reinterpret_cast<char*>(raw.data()), static_cast<std::streamsize>(raw.size()));
            if (!f || f.peek() != std::char_traits<char>::eof())
                throw std::runtime_error("ukuran file salah: " + path);
            for (std::size_t i = 0; i < db->dist.size(); ++i)
                db->dist[i] = static_cast<std::uint16_t>(raw[2 * i] | (raw[2 * i + 1] << 8));
            dbs_[{b, w}] = std::move(db);
        }
}

}  // namespace surakarta
