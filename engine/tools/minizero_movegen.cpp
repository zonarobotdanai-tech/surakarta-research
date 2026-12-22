// E7.1: generator langkah Surakarta milik MiniZero (rlglab/minizero), dipanggil
// apa adanya, untuk dibandingkan dengan generator langkah kita (E1/E3.1).
// Tidak ikut CMake engine: dikompilasi oleh engine/scripts/e7_1_run.py dengan
// sumber MiniZero dari luar repo.
//
//   minizero_movegen dump
//       stdin : <36 karakter .BW> <B|W>      (format sama dengan surakarta_movegen_dump)
//       stdout: from-to from-to ...           (urut, indeks baris*6+kolom)
//       Riwayat permainan hanya berisi posisi itu sendiri.
//   minizero_movegen perft --board <36> --side B|W --depth D
//       stdout: <perft_mentah> <perft_minizero>
//       mentah   = semua langkah menurut aturan gerak/tangkap (isLegalActionInternal(a, false))
//       minizero = getLegalActions(): langkah yang mengulang posisi dalam riwayat dilarang
//
// Pemetaan: indeks kita r*6+c = indeks MiniZero y*6+x; B = kPlayer1, W = kPlayer2.
// Semua simetri papan mempertahankan lintasan, jadi pemetaan ini sah.

#include <bits/stdc++.h>  // semua header standar dulu, sebelum trik di bawah

// Akses anggota private/protected env untuk memasang posisi sembarang. Ini hanya
// untuk alat uji; logika MiniZero tidak diubah.
#define private public
#define protected public
#include "surakarta.h"
#undef private
#undef protected

using minizero::env::Player;
using minizero::env::surakarta::SurakartaAction;
using minizero::env::surakarta::SurakartaEnv;

namespace {

Player side_of(char c) { return c == 'W' ? Player::kPlayer2 : Player::kPlayer1; }

void setup(SurakartaEnv& env, const std::string& board, char side) {
    env.reset();
    env.bitboard_.get(Player::kPlayer1).reset();
    env.bitboard_.get(Player::kPlayer2).reset();
    for (int i = 0; i < 36; ++i) {
        if (board[i] == 'B') env.bitboard_.get(Player::kPlayer1).set(i);
        if (board[i] == 'W') env.bitboard_.get(Player::kPlayer2).set(i);
    }
    env.turn_ = side_of(side);
    env.actions_.clear();
    env.bitboard_history_.assign(1, env.bitboard_);
    env.no_capture_plies_ = 0;
    env.hash_key_ = env.computeHashKey();
    env.hashkey_history_.assign(1, env.hash_key_);
}

std::vector<SurakartaAction> raw_moves(const SurakartaEnv& env) {
    std::vector<SurakartaAction> out;
    for (int id = 0; id < env.getPolicySize(); ++id) {
        SurakartaAction a(id, env.getTurn());
        if (env.isLegalActionInternal(a, false)) out.push_back(a);
    }
    return out;
}

bool game_over(const SurakartaEnv& env) {
    return env.bitboard_.get(Player::kPlayer1).none() || env.bitboard_.get(Player::kPlayer2).none();
}

// Perft dihitung seperti E1: berhenti di kedalaman, atau jika satu pihak habis.
std::uint64_t perft(const SurakartaEnv& env, int depth, bool raw) {
    if (depth == 0) return 1;
    if (game_over(env)) return 0;
    const std::vector<SurakartaAction> moves = raw ? raw_moves(env) : env.getLegalActions();
    if (depth == 1) return moves.size();
    std::uint64_t n = 0;
    for (const auto& a : moves) {
        SurakartaEnv child = env;
        if (!child.act(a)) {
            std::fprintf(stderr, "act() menolak langkah %d\n", a.getActionID());
            std::exit(2);
        }
        n += perft(child, depth - 1, raw);
    }
    return n;
}

}  // namespace

int main(int argc, char** argv) {
    SurakartaEnv::setUpEnv();
    if (argc >= 2 && std::string(argv[1]) == "dump") {
        SurakartaEnv env;
        std::string line;
        while (std::getline(std::cin, line)) {
            if (line.empty()) continue;
            std::istringstream in(line);
            std::string board, side;
            in >> board >> side;
            setup(env, board, side[0]);
            std::vector<std::pair<int, int>> mv;
            for (const auto& a : raw_moves(env)) mv.emplace_back(a.getFromPos(), a.getDestPos());
            // Dengan riwayat satu posisi, getLegalActions() harus sama dengan mentah.
            if (env.getLegalActions().size() != mv.size()) {
                std::fprintf(stderr, "getLegalActions != mentah pada %s %s\n", board.c_str(), side.c_str());
                return 2;
            }
            std::sort(mv.begin(), mv.end());
            std::string out;
            for (std::size_t i = 0; i < mv.size(); ++i) {
                if (i) out += ' ';
                out += std::to_string(mv[i].first) + '-' + std::to_string(mv[i].second);
            }
            std::cout << out << '\n';
        }
        return 0;
    }
    if (argc >= 2 && std::string(argv[1]) == "perft") {
        std::string board, side = "B";
        int depth = 1;
        for (int i = 2; i + 1 < argc; i += 2) {
            const std::string k = argv[i];
            if (k == "--board") board = argv[i + 1];
            else if (k == "--side") side = argv[i + 1];
            else if (k == "--depth") depth = std::atoi(argv[i + 1]);
        }
        if (board.size() != 36) { std::fprintf(stderr, "--board harus 36 karakter\n"); return 1; }
        SurakartaEnv env;
        setup(env, board, side[0]);
        std::printf("%llu %llu\n", static_cast<unsigned long long>(perft(env, depth, true)),
                    static_cast<unsigned long long>(perft(env, depth, false)));
        return 0;
    }
    std::fprintf(stderr, "pakai: %s dump | perft --board B --side S --depth D\n", argv[0]);
    return 1;
}
