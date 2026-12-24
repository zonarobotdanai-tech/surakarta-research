// E8: golongkan cara permainan self-play MiniZero berakhir (aturan K1, env_surakarta_draw_rules=true).
//
// Input (stdin): baris-baris SGF MiniZero, satu permainan per baris; langkah ditulis B[id]/W[id],
// id = asal*36 + tujuan. Permainan diputar ulang dari posisi awal di env MiniZero.
// Output (stdout, CSV): game,len,re,reason,nB,nW,captures,last_capture_ply,plies_le8
//   plies_le8: jumlah posisi (setelah tiap langkah) dengan total bidak <= 8 (wilayah database K1)
//   reason: wipeout | repetition | no_capture_limit | no_legal_moves | not_terminal (= menyerah)
//           | illegal (langkah tidak sah; seharusnya tidak pernah terjadi)
// Dikompilasi oleh engine/scripts/e8_analyze.py bersama sumber MiniZero.

#include <bits/stdc++.h>

#define private public
#define protected public
#include "surakarta.h"
#undef private
#undef protected
#include "configuration.h"

using minizero::env::Player;
using minizero::env::surakarta::SurakartaAction;
using minizero::env::surakarta::SurakartaEnv;

// Pemakaian: e8_games [draw_rules=1] [repetition_draw=1] < file.sgf
//   K1: 1 1 (bawaan) | aturan asli MiniZero: 0 | pengulangan dilarang: 1 0
int main(int argc, char** argv) {
    minizero::config::env_board_size = 6;
    minizero::config::env_surakarta_draw_rules = argc > 1 ? std::atoi(argv[1]) != 0 : true;
    minizero::config::env_surakarta_repetition_draw = argc > 2 ? std::atoi(argv[2]) != 0 : true;
    std::ios::sync_with_stdio(false);
    std::cout << "game,len,re,reason,nB,nW,captures,last_capture_ply,plies_le8\n";
    std::string line;
    std::regex mv(R"(;([BW])\[(\d+)\])"), re(R"(RE\[([^\]]*)\])");
    int game = 0;
    while (std::getline(std::cin, line)) {
        if (line.find("GM[surakarta]") == std::string::npos) continue;
        std::smatch m;
        std::string res = std::regex_search(line, m, re) ? m[1].str() : "";
        SurakartaEnv env;
        env.reset();
        int len = 0, caps = 0, last_cap = 0, le8 = 0;
        std::string reason;
        for (auto it = std::sregex_iterator(line.begin(), line.end(), mv); it != std::sregex_iterator(); ++it) {
            Player p = (*it)[1].str() == "B" ? Player::kPlayer1 : Player::kPlayer2;
            SurakartaAction a(std::stoi((*it)[2].str()), p);
            int before = env.bitboard_.get(env.turn_ == Player::kPlayer1 ? Player::kPlayer2 : Player::kPlayer1).count();
            if (p != env.turn_ || !env.isLegalAction(a)) { reason = "illegal"; break; }
            env.act(a);
            ++len;
            int after = env.bitboard_.get(p == Player::kPlayer1 ? Player::kPlayer2 : Player::kPlayer1).count();
            if (after < before) { ++caps; last_cap = len; }
            if (env.bitboard_.get(Player::kPlayer1).count() + env.bitboard_.get(Player::kPlayer2).count() <= 8) ++le8;
        }
        int nB = env.bitboard_.get(Player::kPlayer1).count(), nW = env.bitboard_.get(Player::kPlayer2).count();
        if (reason.empty()) {
            if (nB == 0 || nW == 0) reason = "wipeout";
            else if (env.isRepetition()) reason = "repetition";
            else if (env.no_capture_plies_ >= minizero::config::env_surakarta_no_capture_plies) reason = "no_capture_limit";
            else if (env.isTerminal()) reason = "no_legal_moves";
            else reason = "not_terminal";
        }
        std::cout << game++ << ',' << len << ',' << res << ',' << reason << ',' << nB << ',' << nW << ','
                  << caps << ',' << last_cap << ',' << le8 << '\n';
    }
}
