// perft untuk E3.1.
//
//   surakarta_perft                 jalankan semua posisi acuan, keluar 1 jika ada yang beda
//   surakarta_perft --divide D      divide posisi awal pada kedalaman D
//   surakarta_perft --board <36> --side B|W --depth D [--divide]
//
// Angka acuan sama dengan RESEARCH_BRIEF E1 dan latihan/representasi-1d/test_perft.py.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "surakarta/board.hpp"

using namespace surakarta;

namespace {

struct Reference {
    const char* name;
    Board board;
    std::vector<std::uint64_t> counts;
};

using Coords = std::vector<std::pair<int, int>>;   // (baris, kolom)

// Papan dari koordinat, sama seperti fungsi posisi() di test Python.
Board board_from(const Coords& black, const Coords& white) {
    Board b = empty_board();
    for (auto [r, c] : black) b[r * SIZE + c] = BLACK;
    for (auto [r, c] : white) b[r * SIZE + c] = WHITE;
    return b;
}

// Posisi B: Contoh B dari pelajaran (tangkapan lewat jalan memutar).
// Posisi M: posisi tengah permainan yang padat (persilangan, penghalang).
const std::vector<Reference>& references() {
    static const std::vector<Reference> refs = {
        {"awal", initial_board(), {16, 256, 5382, 111122, 2572484}},
        {"B", board_from({{1, 0}}, {{1, 3}}), {6, 44, 247}},
        {"M", board_from({{4, 0}, {4, 2}, {3, 3}, {5, 4}}, {{1, 1}, {2, 2}, {1, 4}}),
         {25, 603, 14580}},
    };
    return refs;
}

double seconds_since(std::chrono::steady_clock::time_point t0) {
    return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
}

void divide(const Board& b, Piece side, int depth) {
    std::uint64_t total = 0;
    for (const Move& m : legal_moves(b, side)) {
        const std::uint64_t n = perft(apply_move(b, m), opponent(side), depth - 1);
        std::printf("(%d,%d)->(%d,%d): %llu\n", m.from / SIZE, m.from % SIZE, m.to / SIZE,
                    m.to % SIZE, static_cast<unsigned long long>(n));
        total += n;
    }
    std::printf("total: %llu\n", static_cast<unsigned long long>(total));
}

}  // namespace

int main(int argc, char** argv) {
    std::string board_arg, side_arg = "B";
    int depth = 0;
    bool want_divide = false;
    for (int i = 1; i < argc; ++i) {
        if (!std::strcmp(argv[i], "--board") && i + 1 < argc) board_arg = argv[++i];
        else if (!std::strcmp(argv[i], "--side") && i + 1 < argc) side_arg = argv[++i];
        else if (!std::strcmp(argv[i], "--depth") && i + 1 < argc) depth = std::atoi(argv[++i]);
        else if (!std::strcmp(argv[i], "--divide")) {
            want_divide = true;
            if (i + 1 < argc && argv[i + 1][0] != '-') depth = std::atoi(argv[++i]);
        } else {
            std::fprintf(stderr, "argumen tidak dikenal: %s\n", argv[i]);
            return 2;
        }
    }

    if (want_divide || !board_arg.empty()) {
        const Board b = board_arg.empty() ? initial_board() : from_compact(board_arg);
        const Piece side = side_arg == "W" ? WHITE : BLACK;
        if (want_divide) divide(b, side, depth);
        else std::printf("%llu\n", static_cast<unsigned long long>(perft(b, side, depth)));
        return 0;
    }

    bool all_ok = true;
    for (const Reference& ref : references()) {
        const Board& b = ref.board;
        for (std::size_t d = 0; d < ref.counts.size(); ++d) {
            const auto t0 = std::chrono::steady_clock::now();
            const std::uint64_t got = perft(b, BLACK, static_cast<int>(d + 1));
            const bool ok = got == ref.counts[d];
            all_ok = all_ok && ok;
            std::printf("%5s perft(%zu) = %10llu  acuan %10llu  %s  (%.3f s)\n", ref.name, d + 1,
                        static_cast<unsigned long long>(got),
                        static_cast<unsigned long long>(ref.counts[d]), ok ? "OK" : "BEDA",
                        seconds_since(t0));
        }
    }
    std::printf("E3.1 perft %s\n", all_ok ? "LULUS" : "GAGAL");
    return all_ok ? 0 : 1;
}
