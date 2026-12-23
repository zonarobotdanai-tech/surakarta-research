// E7: uji aturan akhir Surakarta MiniZero (cabang surakarta-k1-rules) terhadap database K1.
//
// Pengaturan baru MiniZero: env_surakarta_draw_rules
//   false (asli): batas tanpa tangkapan dan tanpa langkah legal -> bidak terbanyak menang;
//                 langkah yang mengulang posisi dilarang.
//   true  (K1)  : batas tanpa tangkapan, tanpa langkah legal, dan posisi berulang -> SERI;
//                 mengulang posisi boleh, dan langsung mengakhiri permainan.
//
// Tidak ikut CMake engine: dikompilasi oleh engine/scripts/e7_run.py bersama sumber MiniZero
// dan sumber engine kita (board, index, retro).
//
// Mode:
//   perft --board <36> --side B|W --depth D --draw-rules 0|1
//       stdout: <perft MiniZero> <perft acuan engine kita dengan aturan yang sama>
//   scenarios
//       kasus buatan: buntu, batas 50 ply, pengulangan, habis bidak; kedua aturan. Cetak PASS/FAIL.
//   dbcheck --db DIR --class BvW --samples N --seed S
//       posisi MENANG/KALAH: mainkan jalur optimal DB di env MiniZero (kedua aturan); permainan harus
//       berakhir tepat setelah DTW ply dengan pemenang yang benar.
//       posisi SERI: mainkan langkah acak yang mempertahankan nilai seri (DB) di env MiniZero aturan K1;
//       permainan harus berakhir seri.

#include <bits/stdc++.h>

#include "surakarta/board.hpp"
#include "surakarta/index.hpp"
#include "surakarta/retro.hpp"

#define private public
#define protected public
#include "surakarta.h"
#undef private
#undef protected
#include "configuration.h"

using minizero::env::Player;
using minizero::env::surakarta::SurakartaAction;
using minizero::env::surakarta::SurakartaEnv;
namespace sk = surakarta;

namespace {

void set_rules(bool draw) { minizero::config::env_surakarta_draw_rules = draw; }

void setup(SurakartaEnv& env, const std::string& board, char side) {
    env.reset();
    env.bitboard_.get(Player::kPlayer1).reset();
    env.bitboard_.get(Player::kPlayer2).reset();
    for (int i = 0; i < 36; ++i) {
        if (board[i] == 'B') env.bitboard_.get(Player::kPlayer1).set(i);
        if (board[i] == 'W') env.bitboard_.get(Player::kPlayer2).set(i);
    }
    env.turn_ = side == 'W' ? Player::kPlayer2 : Player::kPlayer1;
    env.actions_.clear();
    env.bitboard_history_.assign(1, env.bitboard_);
    env.no_capture_plies_ = 0;
    env.hash_key_ = env.computeHashKey();
    env.hashkey_history_.assign(1, env.hash_key_);
}

std::string board_of(const SurakartaEnv& env) {
    std::string b(36, '.');
    for (int i = 0; i < 36; ++i) {
        if (env.bitboard_.get(Player::kPlayer1).test(i)) b[i] = 'B';
        if (env.bitboard_.get(Player::kPlayer2).test(i)) b[i] = 'W';
    }
    return b;
}

sk::Piece piece_of(Player p) { return p == Player::kPlayer1 ? sk::BLACK : sk::WHITE; }

bool act_move(SurakartaEnv& env, int from, int to) {
    for (const auto& a : env.getLegalActions())
        if (a.getFromPos() == from && a.getDestPos() == to) return env.act(a);
    return false;
}

// ---------------------------------------------------------------- perft
std::uint64_t perft_mz(const SurakartaEnv& env, int depth) {
    if (depth == 0) return 1;
    if (env.isTerminal()) return 0;
    const auto moves = env.getLegalActions();
    std::uint64_t n = 0;
    for (const auto& a : moves) {
        if (depth == 1) { ++n; continue; }
        SurakartaEnv child = env;
        if (!child.act(a)) { std::fprintf(stderr, "act() menolak langkah\n"); std::exit(2); }
        n += perft_mz(child, depth - 1);
    }
    return n;
}

// Acuan: engine kita + riwayat posisi + penghitung tanpa tangkapan, aturan ditulis ulang di sini.
struct RefState {
    sk::Board b;
    sk::Piece side;
    int no_capture;
    std::vector<std::pair<sk::Board, sk::Piece>> history;   // termasuk posisi sekarang
};

bool ref_terminal(const RefState& s, bool draw) {
    if (s.no_capture >= 50) return true;
    if (sk::count(s.b, sk::BLACK) == 0 || sk::count(s.b, sk::WHITE) == 0) return true;
    if (draw) {
        for (std::size_t i = 0; i + 1 < s.history.size(); ++i)
            if (s.history[i] == s.history.back()) return true;
    }
    return false;   // buntu ditangani lewat daftar langkah kosong
}

std::vector<sk::Move> ref_moves(const RefState& s, bool draw) {
    std::vector<sk::Move> ms = sk::legal_moves(s.b, s.side), out;
    if (draw) return ms;
    for (const auto& m : ms) {   // aturan asli: larang posisi yang sudah ada di riwayat
        const auto nb = sk::apply_move(s.b, m);
        bool rep = false;
        for (const auto& h : s.history) rep |= (h.first == nb && h.second == sk::opponent(s.side));
        if (!rep) out.push_back(m);
    }
    return out;
}

std::uint64_t perft_ref(RefState& s, int depth, bool draw) {
    if (depth == 0) return 1;
    if (ref_terminal(s, draw)) return 0;
    const auto ms = ref_moves(s, draw);
    if (depth == 1) return ms.size();
    std::uint64_t n = 0;
    for (const auto& m : ms) {
        RefState c{sk::apply_move(s.b, m), sk::opponent(s.side),
                   s.b[m.to] != sk::EMPTY ? 0 : s.no_capture + 1, s.history};
        c.history.push_back({c.b, c.side});
        n += perft_ref(c, depth - 1, draw);
    }
    return n;
}

// ---------------------------------------------------------------- scenarios
int failures = 0;
void check(bool ok, const std::string& what) {
    std::printf("%s  %s\n", ok ? "PASS" : "FAIL", what.c_str());
    if (!ok) ++failures;
}

int scenarios() {
    // 1. Buntu: B di sudut (0,0) dikelilingi W di (0,1),(1,0),(1,1); B jalan, tidak ada langkah.
    std::string stuck(36, '.');
    stuck[0] = 'B'; stuck[1] = 'W'; stuck[6] = 'W'; stuck[7] = 'W';
    for (bool draw : {false, true}) {
        set_rules(draw);
        SurakartaEnv env;
        setup(env, stuck, 'B');
        const float r = env.getEvalScore();
        check(env.getLegalActions().empty() && env.isTerminal() &&
                  (draw ? r == 0.0f : r == -1.0f),
              std::string("buntu (1 lawan 3) -> ") + (draw ? "seri" : "W menang (bidak terbanyak)"));
    }
    // 2. Batas 50 ply tanpa tangkapan: 2 B lawan 1 W, berjalan di sudut tanpa saling ancam.
    //    Dicari permainan acak tanpa tangkapan yang mencapai 50 ply.
    for (bool draw : {false, true}) {
        set_rules(draw);
        std::mt19937 rng(7);
        bool done = false;
        for (int attempt = 0; attempt < 2000 && !done; ++attempt) {
            SurakartaEnv env;
            std::string b(36, '.');
            b[0] = 'B'; b[35] = 'B'; b[5] = 'W';   // ketiga bidak di sudut
            setup(env, b, 'B');
            bool captured = false;
            while (!env.isTerminal()) {
                auto ms = env.getLegalActions();
                std::vector<SurakartaAction> quiet;
                for (const auto& a : ms)
                    if (!env.bitboard_.get(a.nextPlayer()).test(a.getDestPos())) quiet.push_back(a);
                if (quiet.empty()) { captured = true; break; }
                env.act(quiet[rng() % quiet.size()]);
            }
            if (captured || env.no_capture_plies_ < 50) continue;
            const float r = env.getEvalScore();
            check(draw ? r == 0.0f : r == 1.0f,
                  std::string("50 ply tanpa tangkapan (2 lawan 1) -> ") +
                      (draw ? "seri" : "B menang (bidak terbanyak)"));
            done = true;
        }
        if (!done) check(false, "50 ply tanpa tangkapan: tidak menemukan permainan uji");
    }
    // 3. Pengulangan: B dan W bolak-balik; posisi awal kembali setelah 4 ply.
    {
        std::string b(36, '.');
        b[0] = 'B'; b[35] = 'W';
        for (bool draw : {false, true}) {
            set_rules(draw);
            SurakartaEnv env;
            setup(env, b, 'B');
            const bool ok1 = act_move(env, 0, 1) && act_move(env, 35, 34) && act_move(env, 1, 0);
            if (draw) {
                const bool ok2 = act_move(env, 34, 35);
                check(ok1 && ok2 && env.isTerminal() && env.getEvalScore() == 0.0f,
                      "pengulangan posisi -> boleh, permainan berakhir seri");
            } else {
                bool allowed = false;
                for (const auto& a : env.getLegalActions())
                    allowed |= (a.getFromPos() == 34 && a.getDestPos() == 35);
                check(ok1 && !allowed && !env.isTerminal(),
                      "pengulangan posisi -> langkah dilarang (aturan asli)");
            }
        }
    }
    // 4. Habis bidak: W tinggal 0 -> B menang di kedua aturan.
    for (bool draw : {false, true}) {
        set_rules(draw);
        std::string b(36, '.');
        b[7] = 'B'; b[10] = 'B';
        SurakartaEnv env;
        setup(env, b, 'W');
        check(env.isTerminal() && env.getEvalScore() == 1.0f,
              std::string("lawan habis bidak -> menang (") + (draw ? "aturan K1" : "aturan asli") + ")");
    }
    std::printf("scenarios: %d gagal\n", failures);
    return failures == 0 ? 0 : 1;
}

// ---------------------------------------------------------------- dbcheck
int dbcheck(const std::string& db, const std::string& cls, long samples, unsigned seed) {
    int B = 0, W = 0;
    std::sscanf(cls.c_str(), "%dv%d", &B, &W);
    sk::Tablebase tb(db);
    for (int b = 1; b <= B; ++b)
        for (int w = 1; w <= W; ++w) tb.load_class(b, w);
    const sk::ClassDB& cdb = tb.at(B, W);
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<std::uint64_t> pick(0, cdb.index.states() - 1);
    long n_dec = 0, n_draw = 0, bad_dec[2] = {0, 0}, bad_draw = 0, draw_by[3] = {0, 0, 0};
    for (long i = 0; i < samples; ++i) {
        const std::uint64_t s = pick(rng);
        const sk::Board start = cdb.index.rep_board(s / 2);
        const char side = s % 2 == 0 ? 'B' : 'W';
        const auto v = static_cast<sk::Value>(cdb.value[s]);
        const int d = cdb.dist[s];
        if (v != sk::DRAW) {
            ++n_dec;
            for (int r = 0; r < 2; ++r) {
                set_rules(r == 1);
                SurakartaEnv env;
                setup(env, sk::to_compact(start), side);
                const Player winner = (v == sk::WIN) == (side == 'B') ? Player::kPlayer1 : Player::kPlayer2;
                int dist = d, plies = 0;
                bool ok = true;
                while (!env.isTerminal() && ok) {
                    const sk::Board b = sk::from_compact(board_of(env));
                    const sk::Piece me = piece_of(env.getTurn());
                    sk::Move best{};
                    int best_d = -1;
                    bool found = false;
                    for (const auto& m : sk::legal_moves(b, me)) {
                        auto [cv, cd] = tb.lookup(sk::apply_move(b, m), sk::opponent(me));
                        if (env.getTurn() == winner) {
                            if (cv == sk::LOSS && cd == dist - 1) { best = m; found = true; break; }
                        } else if (cv == sk::WIN && cd > best_d) { best_d = cd; best = m; found = true; }
                    }
                    ok = found && act_move(env, best.from, best.to);
                    --dist;
                    ++plies;
                }
                const float want = winner == Player::kPlayer1 ? 1.0f : -1.0f;
                if (!(ok && env.isTerminal() && plies == d && env.getEvalScore() == want)) ++bad_dec[r];
            }
        } else {
            ++n_draw;
            set_rules(true);
            SurakartaEnv env;
            setup(env, sk::to_compact(start), side);
            std::mt19937 r2(static_cast<unsigned>(s));
            bool ok = true;
            int plies = 0;
            while (!env.isTerminal() && ok && plies < 1000) {
                const sk::Board b = sk::from_compact(board_of(env));
                const sk::Piece me = piece_of(env.getTurn());
                std::vector<sk::Move> keep;   // langkah yang mempertahankan seri
                for (const auto& m : sk::legal_moves(b, me)) {
                    auto [cv, cd] = tb.lookup(sk::apply_move(b, m), sk::opponent(me));
                    if (cv == sk::DRAW) keep.push_back(m);
                }
                if (keep.empty()) { ok = false; break; }
                const sk::Move m = keep[r2() % keep.size()];
                ok = act_move(env, m.from, m.to);
                ++plies;
            }
            if (!(ok && env.isTerminal() && env.getEvalScore() == 0.0f)) ++bad_draw;
            else if (env.no_capture_plies_ >= 50) ++draw_by[0];
            else if (env.isRepetition()) ++draw_by[1];
            else ++draw_by[2];
        }
    }
    std::printf("%s menang/kalah %ld: gagal aturan asli %ld, gagal aturan K1 %ld | seri %ld: gagal %ld "
                "(berakhir: 50 ply %ld, ulangan %ld, buntu %ld)\n",
                cls.c_str(), n_dec, bad_dec[0], bad_dec[1], n_draw, bad_draw, draw_by[0], draw_by[1],
                draw_by[2]);
    return (bad_dec[0] || bad_dec[1] || bad_draw) ? 1 : 0;
}

}  // namespace

int main(int argc, char** argv) {
    SurakartaEnv::setUpEnv();
    const std::string mode = argc >= 2 ? argv[1] : "";
    std::map<std::string, std::string> a;
    for (int i = 2; i + 1 < argc; i += 2) a[argv[i]] = argv[i + 1];
    if (mode == "perft") {
        const bool draw = a["--draw-rules"] == "1";
        set_rules(draw);
        const std::string board = a["--board"];
        const char side = a.count("--side") ? a["--side"][0] : 'B';
        const int depth = std::stoi(a["--depth"]);
        SurakartaEnv env;
        setup(env, board, side);
        RefState s{sk::from_compact(board), side == 'W' ? sk::WHITE : sk::BLACK, 0, {}};
        s.history.push_back({s.b, s.side});
        std::printf("%llu %llu\n", static_cast<unsigned long long>(perft_mz(env, depth)),
                    static_cast<unsigned long long>(perft_ref(s, depth, draw)));
        return 0;
    }
    if (mode == "scenarios") return scenarios();
    if (mode == "dbcheck")
        return dbcheck(a["--db"], a["--class"], std::stol(a["--samples"]),
                       static_cast<unsigned>(std::stoul(a.count("--seed") ? a["--seed"] : "1")));
    std::fprintf(stderr, "pakai: %s perft|scenarios|dbcheck ...\n", argv[0]);
    return 1;
}
