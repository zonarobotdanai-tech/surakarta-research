// Unit test E3.2: angka yang sama dengan test_indexing.py (Level 7).
#include <cstdio>
#include <set>
#include <vector>

#include "surakarta/index.hpp"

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

std::uint64_t rank_of(std::vector<std::uint8_t> cells) {
    return rank_subset(cells.data(), static_cast<int>(cells.size()));
}

std::vector<std::uint8_t> unrank_of(std::uint64_t r, int k) {
    std::vector<std::uint8_t> out(k);
    unrank_subset(r, k, out.data());
    return out;
}

Board board_of(std::vector<int> black, std::vector<int> white) {
    Board b = empty_board();
    for (int i : black) b[i] = BLACK;
    for (int i : white) b[i] = WHITE;
    return b;
}

void test_binom() {
    CHECK(binom(36, 3) == 7140);
    CHECK(binom(12, 3) == 220);
    CHECK(binom(7, 2) == 21);
    CHECK(binom(2, 5) == 0);
}

void test_rank() {
    CHECK(rank_of({}) == 0);
    CHECK(rank_of({1, 3}) == 4);
    CHECK(rank_of({3, 7, 12}) == 244);
    CHECK(rank_of({0, 1, 5}) == 10);
    CHECK(rank_of({2, 4, 6}) == 28);
    CHECK((unrank_of(244, 3) == std::vector<std::uint8_t>{3, 7, 12}));
    CHECK((unrank_of(10, 3) == std::vector<std::uint8_t>{0, 1, 5}));
    CHECK((unrank_of(binom(36, 4) - 1, 4) == std::vector<std::uint8_t>{32, 33, 34, 35}));
    // padat tanpa celah: semua himpunan 3 petak dari 0..9
    std::set<std::uint64_t> seen;
    for (int a = 0; a < 10; ++a)
        for (int b = a + 1; b < 10; ++b)
            for (int c = b + 1; c < 10; ++c)
                seen.insert(rank_of({static_cast<std::uint8_t>(a), static_cast<std::uint8_t>(b),
                                     static_cast<std::uint8_t>(c)}));
    CHECK(seen.size() == binom(10, 3) && *seen.rbegin() == binom(10, 3) - 1);
}

void test_position_index() {
    CHECK(class_size(2, 1) == 21420);
    CHECK(class_size(3, 3) == 38955840);
    CHECK(position_index(board_of({0, 1}, {2})) == 0);
    CHECK(position_index(board_of({3, 7}, {12})) == 826);
    CHECK(position_index(board_of({34, 35}, {33})) == class_size(2, 1) - 1);
    CHECK(index_to_board(826, 2, 1) == board_of({3, 7}, {12}));
    CHECK(state_index(board_of({3, 7}, {12}), WHITE) == 2 * 826 + 1);
    const Board start = initial_board();
    CHECK(index_to_board(position_index(start), 12, 12) == start);
}

void test_symmetry() {
    // identitas, dan setiap simetri adalah permutasi
    for (int s = 0; s < NUM_SYMMETRIES; ++s) {
        std::set<int> img(symmetries()[s].begin(), symmetries()[s].end());
        CHECK(img.size() == static_cast<std::size_t>(N));
    }
    CHECK(transform(initial_board(), 0) == initial_board());
    // 1v1: 330 wakil keadaan (E4-run01) = 165 posisi
    const ClassIndex c11(1, 1);
    CHECK(c11.states() == 330);
    const ClassIndex c21(2, 1);
    CHECK(c21.states() == 5430);
    const Board b = board_of({6}, {9});    // posisi B
    for (int s = 0; s < NUM_SYMMETRIES; ++s) CHECK(c11.rep_id(transform(b, s)) == c11.rep_id(b));
}

}  // namespace

int main() {
    test_binom();
    test_rank();
    test_position_index();
    test_symmetry();
    if (failures == 0) std::printf("semua test indexing lulus\n");
    return failures == 0 ? 0 : 1;
}
