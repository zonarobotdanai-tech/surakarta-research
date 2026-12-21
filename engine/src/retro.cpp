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
    slot = std::make_unique<ClassDB>(b, w, class_path(b, w, ".reps"));
    ClassDB& db = *slot;
    const std::uint64_t n_states = db.index.states();
    if (n_states > 0xFFFFFFFFull) throw std::length_error("terlalu banyak keadaan");
    const int T = num_threads();

    // 1. Benih dari tangkapan (anak di kelas lebih kecil, nilainya sudah pasti).
    //    benih MENANG di lapis d+1: ada tangkapan ke LOSS-d (d terkecil)
    //    benih KALAH  di lapis d+1: SEMUA tangkapan ke WIN, terjauh WIN-d
    //    (tanpa tangkapan: tidak ada benih KALAH). Disimpan per thread dan per lapis,
    //    hanya untuk keadaan yang punya benih, supaya hemat memori.
    using Buckets = std::vector<std::vector<std::uint32_t>>;
    std::vector<Buckets> win_seed(T), loss_seed(T);
    std::vector<int> max_seed_t(T, 0);
    auto bucket = [](Buckets& v, int n, std::uint32_t s) {
        if (static_cast<int>(v.size()) <= n) v.resize(n + 1);
        v[n].push_back(s);
    };
#pragma omp parallel for schedule(dynamic, 4096)
    for (std::int64_t r = 0; r < static_cast<std::int64_t>(db.index.positions()); ++r) {
        const int tid = thread_id();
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
            const auto s = static_cast<std::uint32_t>(2 * static_cast<std::uint64_t>(r) + t);
            if (best_loss >= 0) {
                bucket(win_seed[tid], best_loss + 1, s);
                max_seed_t[tid] = std::max(max_seed_t[tid], best_loss + 1);
            } else if (all_win) {
                bucket(loss_seed[tid], worst_win + 1, s);
                max_seed_t[tid] = std::max(max_seed_t[tid], worst_win + 1);
            }
        }
    }
    const int max_seed = *std::max_element(max_seed_t.begin(), max_seed_t.end());
    // ambil (dan lepaskan dari memori) semua benih lapis n dari setiap thread
    auto take = [](std::vector<Buckets>& seeds, int n, std::vector<std::uint32_t>& out) {
        for (auto& per_thread : seeds)
            if (n < static_cast<int>(per_thread.size())) {
                out.insert(out.end(), per_thread[n].begin(), per_thread[n].end());
                std::vector<std::uint32_t>().swap(per_thread[n]);
            }
    };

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
    //    Pendahulu dihitung per potongan (CHUNK keadaan) supaya memori tetap kecil:
    //    satu lapis bisa berisi ratusan juta keadaan, masing-masing puluhan pendahulu.
    //    Label boleh langsung ditulis per potongan: label MENANG-n hanya bergantung
    //    pada KALAH-(n-1); kandidat KALAH-n yang anaknya baru berlabel KALAH-n gagal,
    //    sama seperti jika anak itu belum berlabel.
    constexpr std::size_t CHUNK = std::size_t{1} << 21;
    auto in_chunks = [&](const std::vector<std::uint32_t>& states, auto&& handle) {
        for (std::size_t lo = 0; lo < states.size(); lo += CHUNK) {
            const std::size_t hi = std::min(states.size(), lo + CHUNK);
            handle(predecessors(std::vector<std::uint32_t>(states.begin() + lo, states.begin() + hi)));
        }
    };
    std::vector<std::uint32_t> prev_win, prev_loss;
    int n = 1;
    for (;; ++n) {
        // MENANG-n: pendahulu keadaan KALAH-(n-1), plus benih tangkapan.
        std::vector<std::uint32_t> new_win;
        auto mark_win = [&](const std::vector<std::uint32_t>& cand) {
            for (std::uint32_t s : cand)
                if (db.dist[s] == 0) {
                    db.value[s] = WIN;
                    db.dist[s] = static_cast<std::uint16_t>(n);
                    new_win.push_back(s);
                }
        };
        in_chunks(prev_loss, mark_win);
        {
            std::vector<std::uint32_t> seeds;
            take(win_seed, n, seeds);
            mark_win(seeds);
        }

        // KALAH-n: pendahulu keadaan MENANG-(n-1), plus benih; dicek maju.
        std::vector<std::uint32_t> new_loss;
        auto check_loss = [&](std::vector<std::uint32_t> cand) {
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
            for (std::size_t k = 0; k < cand.size(); ++k)
                if (is_loss[k]) {
                    db.value[cand[k]] = LOSS;
                    db.dist[cand[k]] = static_cast<std::uint16_t>(n);
                    new_loss.push_back(cand[k]);
                }
        };
        in_chunks(prev_win, check_loss);
        {
            std::vector<std::uint32_t> seeds;
            take(loss_seed, n, seeds);
            check_loss(std::move(seeds));
        }

        if (verbose && (!new_win.empty() || !new_loss.empty())) {
            std::printf("  %dv%d lapis %3d: %10zu MENANG, %10zu KALAH\n", b, w, n,
                        new_win.size(), new_loss.size());
            std::fflush(stdout);
        }
        if (new_win.empty() && new_loss.empty() && n > max_seed) break;
        prev_win.swap(new_win);
        prev_loss.swap(new_loss);
        std::vector<std::uint32_t>().swap(new_win);
        std::vector<std::uint32_t>().swap(new_loss);
    }

    BuildStats st;
    st.layers = n - 1;
    st.seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return st;
}

std::string Tablebase::class_path(int b, int w, const char* ext) const {
    return folder_ + "/" + std::to_string(b) + "v" + std::to_string(w) + ext;
}

bool Tablebase::on_disk(int b, int w) const {
    std::ifstream f(class_path(b, w, ".bin"), std::ios::binary);
    return static_cast<bool>(f);
}

void Tablebase::save_class(int b, int w) const {
    const ClassDB& db = at(b, w);
    const std::string path = class_path(b, w, ".bin"), tmp = path + ".tmp";
    {
        std::ofstream f(tmp, std::ios::binary);
        f.write(reinterpret_cast<const char*>(db.value.data()),
                static_cast<std::streamsize>(db.value.size()));
        std::vector<unsigned char> raw(2 * db.dist.size());
        for (std::size_t i = 0; i < db.dist.size(); ++i) {
            raw[2 * i] = static_cast<unsigned char>(db.dist[i] & 0xFF);
            raw[2 * i + 1] = static_cast<unsigned char>(db.dist[i] >> 8);
        }
        f.write(reinterpret_cast<const char*>(raw.data()), static_cast<std::streamsize>(raw.size()));
        if (!f) throw std::runtime_error("gagal menulis " + tmp);
    }
    std::rename(tmp.c_str(), path.c_str());
}

void Tablebase::load_class(int b, int w) {
    const std::string path = class_path(b, w, ".bin");
    auto db = std::make_unique<ClassDB>(b, w, class_path(b, w, ".reps"));
    std::ifstream f(path, std::ios::binary);
    f.read(reinterpret_cast<char*>(db->value.data()), static_cast<std::streamsize>(db->value.size()));
    std::vector<unsigned char> raw(2 * db->dist.size());
    f.read(reinterpret_cast<char*>(raw.data()), static_cast<std::streamsize>(raw.size()));
    if (!f || f.peek() != std::char_traits<char>::eof())
        throw std::runtime_error("ukuran file salah: " + path);
    for (std::size_t i = 0; i < db->dist.size(); ++i)
        db->dist[i] = static_cast<std::uint16_t>(raw[2 * i] | (raw[2 * i + 1] << 8));
    dbs_[{b, w}] = std::move(db);
}

void Tablebase::load(int max_pieces) {
    for (int total = 2; total <= max_pieces; ++total)
        for (int b = 1; b < total; ++b) load_class(b, total - b);
}

}  // namespace surakarta
