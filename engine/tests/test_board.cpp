// Unit test E3.1: kasus yang sama dengan test Python Level 4-6.
// Tanpa framework: setiap CHECK yang gagal dicetak, keluar 1 jika ada yang gagal.
#include <algorithm>
#include <cstdio>
#include <set>
#include <utility>
#include <vector>

#include "surakarta/board.hpp"

using namespace surakarta;

namespace {

int failures = 0;

#define CHECK(cond)                                                       \
    do {                                                                  \
        if (!(cond)) {                                                    \
            std::printf("GAGAL %s:%d  %s\n", __FILE__, __LINE__, #cond);  \
            ++failures;                                                   \
        }                                                                 \
    } while (0)

int ix(int r, int c) { return r * SIZE + c; }

Board pos(std::vector<std::pair<int, int>> black, std::vector<std::pair<int, int>> white) {
    Board b = empty_board();
    for (auto [r, c] : black) b[ix(r, c)] = BLACK;
    for (auto [r, c] : white) b[ix(r, c)] = WHITE;
    return b;
}

// Himpunan tangkapan satu bidak (seperti captures_from di Python).
std::set<std::pair<int, int>> captures_from(const Board& b, int frm) {
    std::vector<Move> all;
    capture_moves(b, static_cast<Piece>(b[frm]), all);
    std::set<std::pair<int, int>> out;
    for (const Move& m : all)
        if (m.from == frm) out.insert({m.from, m.to});
    return out;
}

void test_neighbors() {
    const Tables& t = tables();
    CHECK((t.neighbors[0] == std::vector<std::uint8_t>{1, 6, 7}));
    CHECK((t.neighbors[3] == std::vector<std::uint8_t>{2, 4, 8, 9, 10}));
    CHECK((t.neighbors[14] == std::vector<std::uint8_t>{7, 8, 9, 13, 15, 19, 20, 21}));
    CHECK(std::find(t.neighbors[5].begin(), t.neighbors[5].end(), 6) == t.neighbors[5].end());
    int total = 0;
    for (const auto& n : t.neighbors) total += static_cast<int>(n.size());
    CHECK(total == 220);
}

void test_circuits() {
    const Tables& t = tables();
    std::vector<int> inner;
    for (int c = 0; c < 6; ++c) inner.push_back(ix(1, c));
    for (int r = 0; r < 6; ++r) inner.push_back(ix(r, 4));
    for (int c = 5; c >= 0; --c) inner.push_back(ix(4, c));
    for (int r = 5; r >= 0; --r) inner.push_back(ix(r, 1));
    CHECK((std::vector<int>(t.circuits[0].begin(), t.circuits[0].end()) == inner));
    for (int k = 0; k < 2; ++k) {
        std::set<int> distinct(t.circuits[k].begin(), t.circuits[k].end());
        CHECK(distinct.size() == 20);
    }
    for (int corner : {ix(0, 0), ix(0, 5), ix(5, 0), ix(5, 5)}) CHECK(t.occurrences[corner].empty());
    // petak persilangan muncul dua kali
    CHECK(t.occurrences[ix(1, 1)].size() == 2);
    CHECK(t.occurrences[ix(1, 2)].size() == 2);   // dalam (baris 1) + luar (kolom 2)
}

void test_passes_loop() {
    CHECK(passes_loop(5, 1) && passes_loop(11, 1) && passes_loop(23, 1));
    CHECK(!passes_loop(4, 1) && !passes_loop(0, 1));
    CHECK(passes_loop(0, -1) && passes_loop(6, -1) && passes_loop(18, -1));
    CHECK(!passes_loop(5, -1) && !passes_loop(23, -1));
}

void test_captures() {
    using P = std::set<std::pair<int, int>>;
    // Contoh A, B, C dari pelajaran
    CHECK((captures_from(pos({{1, 0}}, {{0, 1}}), ix(1, 0)) == P{{ix(1, 0), ix(0, 1)}}));
    CHECK((captures_from(pos({{1, 0}}, {{1, 3}}), ix(1, 0)) == P{{ix(1, 0), ix(1, 3)}}));
    CHECK(captures_from(pos({{1, 0}, {3, 1}}, {{1, 3}}), ix(1, 0)).empty());
    CHECK((captures_from(pos({{1, 1}}, {{2, 1}}), ix(1, 1)) == P{{ix(1, 1), ix(2, 1)}}));
    // lintasan luar
    CHECK((captures_from(pos({{2, 0}}, {{0, 2}}), ix(2, 0)) == P{{ix(2, 0), ix(0, 2)}}));
    // tetangga lewat jalan memutar
    CHECK((captures_from(pos({{1, 2}}, {{1, 3}, {2, 2}}), ix(1, 2)) ==
           P{{ix(1, 2), ix(1, 3)}, {ix(1, 2), ix(2, 2)}}));
    // jalan memutar ditutup bidak sendiri -> tidak ada tangkapan
    CHECK(captures_from(pos({{1, 2}, {1, 1}, {0, 2}}, {{1, 3}, {2, 2}}), ix(1, 2)).empty());
    // pojok tidak bisa menangkap; tidak menangkap bidak sendiri
    CHECK(captures_from(pos({{0, 0}}, {{0, 1}, {1, 0}, {1, 1}}), ix(0, 0)).empty());
    CHECK(captures_from(pos({{1, 0}, {0, 1}}, {}), ix(1, 0)).empty());
}

void test_moves() {
    const Board start = initial_board();
    CHECK(legal_moves(start, BLACK).size() == 16);
    CHECK(legal_moves(start, WHITE).size() == 16);
    std::vector<Move> caps;
    capture_moves(start, BLACK, caps);
    CHECK(caps.empty());
    CHECK(legal_moves(pos({{1, 0}}, {{1, 3}}), BLACK).size() == 6);
    CHECK(legal_moves(pos({{4, 0}, {4, 2}, {3, 3}, {5, 4}}, {{1, 1}, {2, 2}, {1, 4}}), BLACK)
              .size() == 25);
    const Board after = apply_move(pos({{1, 0}}, {{0, 1}}), {static_cast<std::uint8_t>(ix(1, 0)),
                                                              static_cast<std::uint8_t>(ix(0, 1))});
    CHECK(count(after, WHITE) == 0 && count(after, BLACK) == 1);
    CHECK(winner(after) == BLACK);
}

void test_perft() {
    CHECK(perft(initial_board(), BLACK, 0) == 1);
    CHECK(perft(initial_board(), BLACK, 3) == 5382);
    CHECK(perft(pos({{1, 0}}, {{1, 3}}), BLACK, 3) == 247);
    CHECK(perft(pos({{4, 0}, {4, 2}, {3, 3}, {5, 4}}, {{1, 1}, {2, 2}, {1, 4}}), BLACK, 3) == 14580);
    CHECK(perft(pos({{2, 2}}, {}), WHITE, 2) == 0);   // permainan sudah selesai
}

void test_compact() {
    const Board b = pos({{1, 0}}, {{1, 3}});
    CHECK(from_compact(to_compact(b)) == b);
    CHECK(to_compact(initial_board()) == "WWWWWWWWWWWW............BBBBBBBBBBBB");
}

}  // namespace

int main() {
    test_neighbors();
    test_circuits();
    test_passes_loop();
    test_captures();
    test_moves();
    test_perft();
    test_compact();
    if (failures == 0) std::printf("semua test lulus\n");
    return failures == 0 ? 0 : 1;
}
