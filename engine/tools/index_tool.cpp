// Alat E3.2.
//
//   surakarta_index dump
//       stdin:  <36 karakter .BW> <B|W>   per baris
//       stdout: <indeks keadaan penuh>    per baris (sama dengan indexing.state_index Python)
//
//   surakarta_index verify [--max-pieces 6] [--csv file]
//       untuk setiap kelas (b, w) dengan b, w >= 1 dan b + w <= max:
//         - bolak-balik indeks -> papan -> indeks untuk SEMUA posisi
//         - bangun tabel wakil, cek bahwa ke-8 transformasi setiap wakil
//           mendapat nomor padat yang sama dan wakil -> papan -> nomor kembali sama
//         - cetak jumlah wakil (bandingkan dengan Burnside E4)
#include <chrono>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

#include "surakarta/index.hpp"

using namespace surakarta;

namespace {

int dump() {
    std::ios::sync_with_stdio(false);
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream in(line);
        std::string board, side;
        in >> board >> side;
        std::cout << state_index(from_compact(board), side == "W" ? WHITE : BLACK) << '\n';
    }
    return 0;
}

int verify(int max_pieces, const std::string& csv_path) {
    std::FILE* csv = csv_path.empty() ? nullptr : std::fopen(csv_path.c_str(), "w");
    if (csv)
        std::fprintf(csv, "class,pieces,positions,states,rep_positions,rep_states,"
                          "roundtrip_failures,symmetry_failures,seconds\n");
    bool ok = true;
    std::uint64_t total_states = 0, total_reps = 0;
    for (int total = 2; total <= max_pieces; ++total) {
        for (int b = 1; b < total; ++b) {
            const int w = total - b;
            const auto t0 = std::chrono::steady_clock::now();
            const std::uint64_t size = class_size(b, w);

            // 1. bolak-balik untuk semua posisi
            std::uint64_t roundtrip_fail = 0;
            for (std::uint64_t idx = 0; idx < size; ++idx) {
                const Board board = index_to_board(idx, b, w);
                if (count(board, BLACK) != b || count(board, WHITE) != w ||
                    position_index(board) != idx)
                    ++roundtrip_fail;
            }

            // 2. tabel wakil + invariansi simetri
            const ClassIndex ci(b, w);
            std::uint64_t sym_fail = 0;
            for (std::uint64_t id = 0; id < ci.positions(); ++id) {
                const Board board = ci.rep_board(id);
                for (int s = 0; s < NUM_SYMMETRIES; ++s)
                    if (ci.rep_id(transform(board, s)) != id) ++sym_fail;
            }

            const double secs =
                std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            ok = ok && roundtrip_fail == 0 && sym_fail == 0;
            total_states += 2 * size;
            total_reps += ci.states();
            std::printf("%dv%d: %11llu keadaan -> %10llu wakil (%.2fx) | bolak-balik gagal %llu | "
                        "simetri gagal %llu | %.1f s\n",
                        b, w, static_cast<unsigned long long>(2 * size),
                        static_cast<unsigned long long>(ci.states()),
                        static_cast<double>(2 * size) / static_cast<double>(ci.states()),
                        static_cast<unsigned long long>(roundtrip_fail),
                        static_cast<unsigned long long>(sym_fail), secs);
            std::fflush(stdout);
            if (csv)
                std::fprintf(csv, "%dv%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%.2f\n", b, w, total,
                             static_cast<unsigned long long>(size),
                             static_cast<unsigned long long>(2 * size),
                             static_cast<unsigned long long>(ci.positions()),
                             static_cast<unsigned long long>(ci.states()),
                             static_cast<unsigned long long>(roundtrip_fail),
                             static_cast<unsigned long long>(sym_fail), secs);
        }
    }
    std::printf("total sampai %d bidak: %llu keadaan -> %llu wakil (%.2fx)\n", max_pieces,
                static_cast<unsigned long long>(total_states),
                static_cast<unsigned long long>(total_reps),
                static_cast<double>(total_states) / static_cast<double>(total_reps));
    std::printf("E3.2 verify %s\n", ok ? "LULUS" : "GAGAL");
    if (csv) std::fclose(csv);
    return ok ? 0 : 1;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc >= 2 && !std::strcmp(argv[1], "dump")) return dump();
    if (argc >= 2 && !std::strcmp(argv[1], "verify")) {
        int max_pieces = 6;
        std::string csv;
        for (int i = 2; i < argc; ++i) {
            if (!std::strcmp(argv[i], "--max-pieces") && i + 1 < argc) max_pieces = std::atoi(argv[++i]);
            else if (!std::strcmp(argv[i], "--csv") && i + 1 < argc) csv = argv[++i];
        }
        return verify(max_pieces, csv);
    }
    std::fprintf(stderr, "pakai: surakarta_index dump | verify [--max-pieces N] [--csv file]\n");
    return 2;
}
