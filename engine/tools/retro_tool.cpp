// Alat E3.3: bangun dan verifikasi endgame database C++.
//
//   surakarta_retro build   --max-pieces 6 --db DIR [--csv F]
//   surakarta_retro stats   --max-pieces 6 --db DIR [--csv F] [--longest F]
//         statistik per kelas dan per giliran, dihitung atas SEMUA keadaan
//         (setiap wakil diberi bobot ukuran orbitnya), bisa dibandingkan dengan E2
//   surakarta_retro check   --max-pieces 6 --db DIR [--csv F]
//         uji konsistensi: setiap keadaan wakil = hasil hitung ulang dari anaknya
//   surakarta_retro compare-python --max-pieces 4 --db DIR --pydb DIR
//         bandingkan setiap keadaan penuh dengan file database.py (E2)
//   surakarta_retro crosscheck --max-pieces 6 --db DIR [--samples 2000]
//         [--draw-samples 300] [--max-dtw 9] [--seed 2026]
//         search maju dengan memo, TANPA database, pada sampel acak
#include <sys/resource.h>

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <random>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>

#include "surakarta/retro.hpp"

using namespace surakarta;

namespace {

struct Args {
    std::string cmd, db, pydb, csv, longest;
    int resume = 0, max_pieces = 6, samples = 2000, draw_samples = 300, max_dtw = 9;
    unsigned seed = 2026;
};

double peak_rss_mb() {
    rusage u{};
    getrusage(RUSAGE_SELF, &u);
    return u.ru_maxrss / 1024.0;
}

double since(std::chrono::steady_clock::time_point t0) {
    return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
}

std::vector<std::pair<int, int>> classes_up_to(int max_pieces) {
    std::vector<std::pair<int, int>> out;
    for (int total = 2; total <= max_pieces; ++total)
        for (int b = 1; b < total; ++b) out.push_back({b, total - b});
    return out;
}

const char* name(Value v) { return v == WIN ? "MENANG" : v == LOSS ? "KALAH" : "SERI"; }

// Ukuran orbit papan (banyaknya papan berbeda di antara 8 transformasinya).
int orbit_size(const Board& board) {
    std::uint64_t idx[NUM_SYMMETRIES];
    for (int s = 0; s < NUM_SYMMETRIES; ++s) idx[s] = position_index(transform(board, s));
    std::sort(idx, idx + NUM_SYMMETRIES);
    return static_cast<int>(std::unique(idx, idx + NUM_SYMMETRIES) - idx);
}

int cmd_build(const Args& a) {
    // Kelas dibangun dari yang terkecil dan langsung disimpan. Dengan --resume 1,
    // kelas yang file-nya sudah ada dimuat, tidak dibangun ulang. Tangkapan dari kelas
    // dengan t bidak menuju kelas t-1 bidak, jadi kelas < t-1 dilepas dari RAM.
    Tablebase tb(a.db);
    std::FILE* csv = a.csv.empty() ? nullptr : std::fopen(a.csv.c_str(), "w");
    if (csv) std::fprintf(csv, "class,rep_states,layers,build_seconds,peak_rss_mb,source\n");
    const auto t0 = std::chrono::steady_clock::now();
    for (int total = 2; total <= a.max_pieces; ++total) {
        for (int b = 1; b < total - 2; ++b) tb.drop(b, total - 2 - b);
        for (int b = 1; b < total; ++b) {
            const int w = total - b;
            if (a.resume && tb.on_disk(b, w) && total == a.max_pieces) {
                std::printf("%dv%d sudah ada di disk, dilewati\n", b, w);   // tidak dibutuhkan kelas lain
                std::fflush(stdout);
                if (csv) std::fprintf(csv, "%dv%d,,,,%.0f,disk\n", b, w, peak_rss_mb());
                continue;
            }
            if (a.resume && tb.on_disk(b, w)) {
                const auto t1 = std::chrono::steady_clock::now();
                tb.load_class(b, w);
                std::printf("%dv%d dimuat dari disk (%llu keadaan wakil, %.1f s)\n", b, w,
                            static_cast<unsigned long long>(tb.at(b, w).index.states()), since(t1));
                std::fflush(stdout);
                if (csv) std::fprintf(csv, "%dv%d,%llu,,%.2f,%.0f,disk\n", b, w,
                                      static_cast<unsigned long long>(tb.at(b, w).index.states()),
                                      since(t1), peak_rss_mb());
                continue;
            }
            std::printf("%dv%d mulai\n", b, w);
            std::fflush(stdout);
            const BuildStats st = tb.build_class(b, w, true);
            tb.save_class(b, w);
            const auto n = tb.at(b, w).index.states();
            if (total == a.max_pieces) tb.drop(b, w);   // kelas terbesar: tidak dipakai kelas lain
            std::printf("%dv%d selesai: %llu keadaan wakil, %d lapis, %.1f s, puncak memori %.0f MB "
                        "(sejak mulai %.1f menit)\n",
                        b, w, static_cast<unsigned long long>(n), st.layers, st.seconds, peak_rss_mb(),
                        since(t0) / 60);
            std::fflush(stdout);
            if (csv) {
                std::fprintf(csv, "%dv%d,%llu,%d,%.2f,%.0f,build\n", b, w,
                             static_cast<unsigned long long>(n), st.layers, st.seconds, peak_rss_mb());
                std::fflush(csv);
            }
        }
    }
    std::printf("build total %.1f s, disimpan di %s\n", since(t0), a.db.c_str());
    if (csv) std::fclose(csv);
    return 0;
}

int cmd_stats(const Args& a) {
    Tablebase tb(a.db);
    tb.load(a.max_pieces);
    std::FILE* csv = a.csv.empty() ? nullptr : std::fopen(a.csv.c_str(), "w");
    std::FILE* lj = a.longest.empty() ? nullptr : std::fopen(a.longest.c_str(), "w");
    if (csv)
        std::fprintf(csv, "class,to_move,states,win,draw,loss,win_pct,draw_pct,loss_pct,"
                          "longest_win_ply,longest_loss_ply\n");
    if (lj) std::fprintf(lj, "[\n");
    bool first = true;
    for (auto [b, w] : classes_up_to(a.max_pieces)) {
        const ClassDB& db = tb.at(b, w);
        for (int t = 0; t < 2; ++t) {
            std::uint64_t cnt[3] = {0, 0, 0};
            int longest[3] = {0, 0, 0};
            std::uint64_t arg_win = 0;
            const std::int64_t n_rep = static_cast<std::int64_t>(db.index.positions());
            std::uint64_t c0 = 0, c1 = 0, c2 = 0;
#pragma omp parallel for schedule(dynamic, 65536) reduction(+ : c0, c1, c2)
            for (std::int64_t r = 0; r < n_rep; ++r) {
                const std::uint64_t s = 2 * static_cast<std::uint64_t>(r) + t;
                const int o = orbit_size(db.index.rep_board(static_cast<std::uint64_t>(r)));
                if (db.value[s] == DRAW) c0 += o;
                else if (db.value[s] == WIN) c1 += o;
                else c2 += o;
            }
            cnt[DRAW] = c0;
            cnt[WIN] = c1;
            cnt[LOSS] = c2;
            for (std::uint64_t r = 0; r < db.index.positions(); ++r) {   // terjauh: urutan pasti
                const std::uint64_t s = 2 * r + t;
                if (db.dist[s] > longest[db.value[s]]) {
                    longest[db.value[s]] = db.dist[s];
                    if (db.value[s] == WIN) arg_win = r;
                }
            }
            const double tot = static_cast<double>(cnt[0] + cnt[1] + cnt[2]);
            const char* side = t ? "WHITE" : "BLACK";
            std::printf("%dv%d %-5s %11.0f keadaan | MENANG %6.2f%% SERI %6.2f%% KALAH %6.2f%% | "
                        "terjauh MENANG %d KALAH %d\n",
                        b, w, side, tot, 100 * cnt[WIN] / tot, 100 * cnt[DRAW] / tot,
                        100 * cnt[LOSS] / tot, longest[WIN], longest[LOSS]);
            if (csv)
                std::fprintf(csv, "%dv%d,%s,%.0f,%llu,%llu,%llu,%.2f,%.2f,%.2f,%d,%d\n", b, w, side,
                             tot, static_cast<unsigned long long>(cnt[WIN]),
                             static_cast<unsigned long long>(cnt[DRAW]),
                             static_cast<unsigned long long>(cnt[LOSS]), 100 * cnt[WIN] / tot,
                             100 * cnt[DRAW] / tot, 100 * cnt[LOSS] / tot, longest[WIN],
                             longest[LOSS]);
            if (lj && longest[WIN] > 0) {
                std::fprintf(lj, "%s  {\"class\": \"%dv%d\", \"to_move\": \"%s\", \"dtw_ply\": %d, "
                                 "\"board\": \"%s\"}",
                             first ? "" : ",\n", b, w, side, longest[WIN],
                             to_compact(db.index.rep_board(arg_win)).c_str());
                first = false;
            }
        }
        std::fflush(stdout);
    }
    if (lj) {
        std::fprintf(lj, "\n]\n");
        std::fclose(lj);
    }
    if (csv) std::fclose(csv);
    return 0;
}

int cmd_check(const Args& a) {
    Tablebase tb(a.db);
    tb.load(a.max_pieces);
    std::FILE* csv = a.csv.empty() ? nullptr : std::fopen(a.csv.c_str(), "w");
    if (csv) std::fprintf(csv, "class,rep_states,failures,seconds\n");
    std::uint64_t total_fail = 0, total = 0;
    for (auto [b, w] : classes_up_to(a.max_pieces)) {
        const auto t0 = std::chrono::steady_clock::now();
        const ClassDB& db = tb.at(b, w);
        const std::int64_t n = static_cast<std::int64_t>(db.index.states());
        std::uint64_t fail = 0;
#pragma omp parallel for schedule(dynamic, 4096) reduction(+ : fail)
        for (std::int64_t s = 0; s < n; ++s) {
            const Board board = db.index.rep_board(static_cast<std::uint64_t>(s) >> 1);
            auto [v, d] = tb.recompute(board, (s & 1) ? WHITE : BLACK);
            if (v != db.value[s] || d != db.dist[s]) ++fail;
        }
        total_fail += fail;
        total += static_cast<std::uint64_t>(n);
        std::printf("konsistensi %dv%d: %llu gagal dari %lld keadaan wakil (%.1f s)\n", b, w,
                    static_cast<unsigned long long>(fail), static_cast<long long>(n), since(t0));
        std::fflush(stdout);
        if (csv) std::fprintf(csv, "%dv%d,%lld,%llu,%.2f\n", b, w, static_cast<long long>(n),
                              static_cast<unsigned long long>(fail), since(t0));
    }
    std::printf("konsistensi total: %llu gagal dari %llu\n",
                static_cast<unsigned long long>(total_fail), static_cast<unsigned long long>(total));
    if (csv) std::fclose(csv);
    return total_fail == 0 ? 0 : 1;
}

int cmd_compare_python(const Args& a) {
    Tablebase tb(a.db);
    tb.load(a.max_pieces);
    std::uint64_t total_fail = 0, total = 0;
    for (auto [b, w] : classes_up_to(a.max_pieces)) {
        const std::uint64_t n = 2 * class_size(b, w);
        const std::string path = a.pydb + "/" + std::to_string(b) + "v" + std::to_string(w) + ".bin";
        std::ifstream f(path, std::ios::binary);
        std::vector<unsigned char> raw(2 * n);
        f.read(reinterpret_cast<char*>(raw.data()), static_cast<std::streamsize>(raw.size()));
        if (!f) {
            std::printf("tidak bisa membaca %s\n", path.c_str());
            return 1;
        }
        std::uint64_t fail = 0;
        for (std::uint64_t s = 0; s < n; ++s) {
            const Board board = index_to_board(s / 2, b, w);
            auto [v, d] = tb.lookup(board, (s & 1) ? WHITE : BLACK);
            if (v != raw[s] || d != raw[n + s]) ++fail;
        }
        std::printf("C++ vs Python %dv%d: %llu beda dari %llu keadaan\n", b, w,
                    static_cast<unsigned long long>(fail), static_cast<unsigned long long>(n));
        std::fflush(stdout);
        total_fail += fail;
        total += n;
    }
    std::printf("C++ vs Python total: %llu beda dari %llu\n",
                static_cast<unsigned long long>(total_fail), static_cast<unsigned long long>(total));
    return total_fail == 0 ? 0 : 1;
}

// Search maju dengan memo, sama dengan kelas Search di test_database.py.
class Search {
public:
    bool win(const Board& board, Piece player, int d) {
        if (d <= 0) return false;
        const std::uint64_t key = key_of(board, player, d, 0);
        if (auto it = memo_.find(key); it != memo_.end()) return it->second;
        const Piece enemy = opponent(player);
        bool result = false;
        for (const Move& m : legal_moves(board, player)) {
            const Board child = apply_move(board, m);
            if (count(child, enemy) == 0 || loss(child, enemy, d - 1)) {
                result = true;
                break;
            }
        }
        return memo_[key] = result;
    }
    bool loss(const Board& board, Piece player, int d) {
        if (d <= 0) return false;
        const std::uint64_t key = key_of(board, player, d, 1);
        if (auto it = memo_.find(key); it != memo_.end()) return it->second;
        const Piece enemy = opponent(player);
        const std::vector<Move> moves = legal_moves(board, player);
        bool result = !moves.empty();
        for (const Move& m : moves) {
            const Board child = apply_move(board, m);
            if (count(child, enemy) == 0 || !win(child, enemy, d - 1)) {
                result = false;
                break;
            }
        }
        return memo_[key] = result;
    }
    void clear_if_big() {
        if (memo_.size() > 50'000'000) memo_.clear();
    }

private:
    static std::uint64_t key_of(const Board& board, Piece player, int d, int kind) {
        const int b = count(board, BLACK), w = count(board, WHITE);
        const std::uint64_t s = 2 * position_index(board) + (player == WHITE);
        return ((((s * 8 + b) * 8 + w) * 64 + d) << 1) | kind;   // s < 2^27 untuk <= 6 bidak
    }
    std::unordered_map<std::uint64_t, bool> memo_;
};

int cmd_crosscheck(const Args& a) {
    Tablebase tb(a.db);
    tb.load(a.max_pieces);
    std::mt19937_64 rng(a.seed);
    // Sampel acak seragam tanpa menyimpan semua keadaan: hitung dulu banyaknya
    // keadaan menang/kalah (DTW <= max_dtw) dan seri, pilih nomor urut acak, lalu sapu sekali.
    using Item = std::pair<std::pair<int, int>, std::uint64_t>;
    auto is_decided = [&](const ClassDB& db, std::uint64_t s) {
        return db.value[s] != DRAW && db.dist[s] <= a.max_dtw;
    };
    std::uint64_t n_dec = 0, n_draw = 0;
    for (auto [b, w] : classes_up_to(a.max_pieces)) {
        const ClassDB& db = tb.at(b, w);
        for (std::uint64_t s = 0; s < db.index.states(); ++s) {
            if (db.value[s] == DRAW) ++n_draw;
            else if (is_decided(db, s)) ++n_dec;
        }
    }
    auto pick = [&](std::uint64_t pool, int k) {
        std::set<std::uint64_t> chosen;
        std::uniform_int_distribution<std::uint64_t> u(0, pool ? pool - 1 : 0);
        while (pool && chosen.size() < std::min<std::uint64_t>(k, pool)) chosen.insert(u(rng));
        return std::vector<std::uint64_t>(chosen.begin(), chosen.end());
    };
    const auto want_dec = pick(n_dec, a.samples), want_draw = pick(n_draw, a.draw_samples);
    std::vector<Item> dec, dr;
    {
        std::uint64_t i_dec = 0, i_draw = 0;
        std::size_t p_dec = 0, p_draw = 0;
        for (auto [b, w] : classes_up_to(a.max_pieces)) {
            const ClassDB& db = tb.at(b, w);
            for (std::uint64_t s = 0; s < db.index.states(); ++s) {
                if (db.value[s] == DRAW) {
                    if (p_draw < want_draw.size() && want_draw[p_draw] == i_draw) dr.push_back({{b, w}, s}), ++p_draw;
                    ++i_draw;
                } else if (is_decided(db, s)) {
                    if (p_dec < want_dec.size() && want_dec[p_dec] == i_dec) dec.push_back({{b, w}, s}), ++p_dec;
                    ++i_dec;
                }
            }
        }
    }
    std::shuffle(dec.begin(), dec.end(), rng);
    std::shuffle(dr.begin(), dr.end(), rng);
    const auto t0 = std::chrono::steady_clock::now();
    Search search;
    int bad_decided = 0, bad_draw = 0, done = 0;
    for (const auto& [cls, s] : dec) {
        const ClassDB& db = tb.at(cls.first, cls.second);
        const Board board = db.index.rep_board(s >> 1);
        const Piece player = (s & 1) ? WHITE : BLACK;
        const int d = db.dist[s];
        bool ok = db.value[s] == WIN ? search.win(board, player, d) && !search.win(board, player, d - 1)
                                     : search.loss(board, player, d) && !search.loss(board, player, d - 1);
        if (!ok) {
            ++bad_decided;
            std::printf("BEDA %dv%d %s %s %s %d\n", cls.first, cls.second, to_compact(board).c_str(),
                        player == WHITE ? "W" : "B", name(static_cast<Value>(db.value[s])), d);
        }
        search.clear_if_big();
        if (++done % 500 == 0) {
            std::printf("  %d/%zu menang/kalah dicek (%.0f s)\n", done, dec.size(), since(t0));
            std::fflush(stdout);
        }
    }
    done = 0;
    for (const auto& [cls, s] : dr) {
        const ClassDB& db = tb.at(cls.first, cls.second);
        const Board board = db.index.rep_board(s >> 1);
        const Piece player = (s & 1) ? WHITE : BLACK;
        if (search.win(board, player, a.max_dtw) || search.loss(board, player, a.max_dtw)) {
            ++bad_draw;
            std::printf("BEDA SERI %dv%d %s %s\n", cls.first, cls.second, to_compact(board).c_str(),
                        player == WHITE ? "W" : "B");
        }
        search.clear_if_big();
        if (++done % 100 == 0) {
            std::printf("  %d/%zu seri dicek (%.0f s)\n", done, dr.size(), since(t0));
            std::fflush(stdout);
        }
    }
    std::printf("cek silang: %d beda dari %zu menang/kalah (DTW <= %d) | %d beda dari %zu SERI "
                "(tanpa menang/kalah paksa dalam <= %d ply) | %.1f s\n",
                bad_decided, dec.size(), a.max_dtw, bad_draw, dr.size(), a.max_dtw, since(t0));
    return bad_decided == 0 && bad_draw == 0 ? 0 : 1;
}

}  // namespace

int main(int argc, char** argv) {
    Args a;
    if (argc < 2) {
        std::fprintf(stderr, "pakai: surakarta_retro build|stats|check|compare-python|crosscheck ...\n");
        return 2;
    }
    a.cmd = argv[1];
    for (int i = 2; i + 1 < argc; i += 2) {
        const std::string k = argv[i], v = argv[i + 1];
        if (k == "--resume") a.resume = std::stoi(v);
        else if (k == "--max-pieces") a.max_pieces = std::stoi(v);
        else if (k == "--db") a.db = v;
        else if (k == "--pydb") a.pydb = v;
        else if (k == "--csv") a.csv = v;
        else if (k == "--longest") a.longest = v;
        else if (k == "--samples") a.samples = std::stoi(v);
        else if (k == "--draw-samples") a.draw_samples = std::stoi(v);
        else if (k == "--max-dtw") a.max_dtw = std::stoi(v);
        else if (k == "--seed") a.seed = static_cast<unsigned>(std::stoul(v));
        else {
            std::fprintf(stderr, "opsi tidak dikenal: %s\n", k.c_str());
            return 2;
        }
    }
    if (a.db.empty()) {
        std::fprintf(stderr, "--db wajib\n");
        return 2;
    }
    if (a.cmd == "build") return cmd_build(a);
    if (a.cmd == "stats") return cmd_stats(a);
    if (a.cmd == "check") return cmd_check(a);
    if (a.cmd == "compare-python") return cmd_compare_python(a);
    if (a.cmd == "crosscheck") return cmd_crosscheck(a);
    std::fprintf(stderr, "perintah tidak dikenal: %s\n", a.cmd.c_str());
    return 2;
}
