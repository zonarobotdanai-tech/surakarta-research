// Cetak langkah sah untuk cek silang dengan implementasi Python.
//
// Masukan (stdin), satu posisi per baris:   <36 karakter .BW> <B|W>
// Keluaran (stdout), satu baris per posisi: from-to from-to ...   (urut, indeks 0..35)
// Baris kosong berarti tidak ada langkah sah.
#include <algorithm>
#include <iostream>
#include <sstream>
#include <string>

#include "surakarta/board.hpp"

using namespace surakarta;

int main() {
    std::ios::sync_with_stdio(false);
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream in(line);
        std::string board, side;
        in >> board >> side;
        const Board b = from_compact(board);
        std::vector<Move> moves = legal_moves(b, side == "W" ? WHITE : BLACK);
        std::sort(moves.begin(), moves.end());
        std::string out;
        for (std::size_t i = 0; i < moves.size(); ++i) {
            if (i) out += ' ';
            out += std::to_string(moves[i].from) + '-' + std::to_string(moves[i].to);
        }
        std::cout << out << '\n';
    }
    return 0;
}
