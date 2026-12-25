// E10: kategori taktik penentu (lokal vs non-lokal) dari database <= 8 bidak.
//
// Untuk setiap keadaan sampel yang nilainya MENANG atau KALAH, alat ini mengikuti
// jalur optimal dari database (pihak menang memilih langkah tercepat, pihak kalah
// bertahan selama mungkin) sampai pihak yang menang melakukan tangkapan pertama.
// Tangkapan itu disebut "tangkapan penentu". Geometrinya dicatat:
//   cheb  : jarak Chebyshev papan antara penangkap dan target (1..5)
//   loops : jumlah loop sudut yang dilewati (minimum di antara jalur yang mungkin)
//   steps : panjang lintasan dalam petak lintasan (minimum di antara jalur yang mungkin)
//   k     : ply ke berapa tangkapan itu terjadi di jalur optimal (0 = langsung)
// Ditambah: jumlah langkah legal, langkah menang, langkah optimal, dan apakah
// langkah optimal pertama berupa tangkapan atau langkah biasa, jumlah tangkapan legal, dan
// berapa langkah menang yang berupa tangkapan (untuk kelompok "ladder" dan "ladder dengan godaan").
//
// Keluaran: CSV satu baris per sampel. Ringkasan dibuat oleh engine/scripts/e10_run.py.
//
// Opsi --moves 1 (untuk set uji K3/E11): tambah kolom "moves" berisi setiap langkah legal
// "asal-tujuan:N" dengan N = nilai DB posisi sesudah langkah, dari sudut pihak yang jalan
// (W = menang, D = seri, L = kalah). Petak 0..35 baris demi baris, sama dengan indeks MiniZero.
//
// Pemakaian:
//   surakarta_e10 --db engine/db --class 4v4 --samples 100000 --seed 1 --out x.csv [--moves 1]
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>

#include "surakarta/board.hpp"
#include "surakarta/index.hpp"
#include "surakarta/retro.hpp"

using namespace surakarta;

namespace {

struct Geom {
    int loops = 99;
    int steps = 99;
};

// Geometri jalur tangkapan from -> to (salinan logika capture_moves, mencatat jalurnya).
Geom capture_geom(const Board& b, Piece player, int frm, int to) {
    const Tables& t = tables();
    const Piece enemy = opponent(player);
    Geom g;
    for (auto [k, start] : t.occurrences[frm]) {
        const auto& circuit = t.circuits[k];
        for (int dir : {1, -1}) {
            int p = start, loops = 0;
            for (int step = 0; step < CIRCUIT_LEN; ++step) {
                if (passes_loop(p, dir)) ++loops;
                p = (p + dir + CIRCUIT_LEN) % CIRCUIT_LEN;
                const int target = circuit[p];
                if (target == frm || b[target] == EMPTY) continue;
                if (b[target] == enemy && loops > 0 && target == to) {
                    g.loops = std::min(g.loops, loops);
                    g.steps = std::min(g.steps, step + 1);
                }
                break;
            }
        }
    }
    return g;
}

int cheb(int a, int b) {
    return std::max(std::abs(a / SIZE - b / SIZE), std::abs(a % SIZE - b % SIZE));
}

struct Row {
    int value = 0;      // 1 = MENANG, 2 = KALAH (untuk pihak yang jalan)
    int dtw = 0;
    int n_legal = 0, n_win = 0, n_opt = 0;   // n_win/n_opt hanya untuk MENANG
    int opt_capture = -1;                    // langkah optimal pertama: 1 tangkapan, 0 biasa
    int all_opt_capture = -1;                // semua langkah optimal tangkapan?
    int k = -1, cheb = -1, loops = -1, steps = -1;
    int mover_capture = -1;                  // KALAH: ada tangkapan untuk pihak yang jalan?
    int n_capture = 0;                       // jumlah tangkapan legal untuk pihak yang jalan
    int n_win_capture = 0;                   // MENANG: berapa langkah menang yang berupa tangkapan
};

bool is_capture(const Board& b, Move m) { return b[m.to] != EMPTY; }

// Semua langkah legal dengan nilai DB anaknya dari sudut pihak yang jalan.
std::string move_values(const Tablebase& tb, const Board& b, Piece player) {
    std::string out;
    for (const Move& m : legal_moves(b, player)) {
        auto [cv, cd] = tb.lookup(apply_move(b, m), opponent(player));
        (void)cd;
        const char c = cv == LOSS ? 'W' : (cv == WIN ? 'L' : 'D');
        if (!out.empty()) out += ' ';
        out += std::to_string(m.from) + "-" + std::to_string(m.to) + ":" + c;
    }
    return out;
}

Row analyse(const Tablebase& tb, Board b, Piece player, Value v, int d) {
    Row r;
    r.value = v;
    r.dtw = d;
    const Piece winner = v == WIN ? player : opponent(player);
    std::vector<Move> moves = legal_moves(b, player);
    r.n_legal = static_cast<int>(moves.size());
    for (const Move& m : moves) r.n_capture += is_capture(b, m);

    if (v == WIN) {
        bool first = true;
        r.all_opt_capture = 1;
        for (const Move& m : moves) {
            auto [cv, cd] = tb.lookup(apply_move(b, m), opponent(player));
            if (cv != LOSS) continue;
            ++r.n_win;
            r.n_win_capture += is_capture(b, m);
            if (cd == d - 1) {
                ++r.n_opt;
                if (first) { r.opt_capture = is_capture(b, m); first = false; }
                if (!is_capture(b, m)) r.all_opt_capture = 0;
            }
        }
    } else {
        r.mover_capture = 0;
        for (const Move& m : moves)
            if (is_capture(b, m)) { r.mover_capture = 1; break; }
    }

    // Ikuti jalur optimal sampai pihak menang menangkap.
    Piece side = player;
    int dist = d;
    for (int ply = 0; ply < 200; ++ply) {
        const std::vector<Move> ms = legal_moves(b, side);
        Move best{};
        bool found = false;
        int best_d = -1;
        for (const Move& m : ms) {
            auto [cv, cd] = tb.lookup(apply_move(b, m), opponent(side));
            if (side == winner) {
                // cari anak KALAH dengan jarak dist-1 (langkah tercepat); urutan langkah tetap
                if (cv == LOSS && cd == dist - 1) { best = m; found = true; break; }
            } else {
                // pihak kalah: anak MENANG (untuk lawan) dengan jarak terbesar
                if (cv == WIN && cd > best_d) { best_d = cd; best = m; found = true; }
            }
        }
        if (!found) break;   // seharusnya tidak terjadi
        if (side == winner && is_capture(b, best)) {
            const Geom g = capture_geom(b, side, best.from, best.to);
            r.k = ply;
            r.cheb = cheb(best.from, best.to);
            r.loops = g.loops;
            r.steps = g.steps;
            break;
        }
        b = apply_move(b, best);
        side = opponent(side);
        --dist;
    }
    return r;
}

double since(std::chrono::steady_clock::time_point t) {
    return std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count();
}

}  // namespace

int main(int argc, char** argv) {
    std::string db = "engine/db", cls, out;
    long samples = 100000;
    unsigned seed = 1;
    bool with_moves = false;
    for (int i = 1; i + 1 < argc; i += 2) {
        const std::string k = argv[i], val = argv[i + 1];
        if (k == "--db") db = val;
        else if (k == "--class") cls = val;
        else if (k == "--samples") samples = std::stol(val);
        else if (k == "--seed") seed = static_cast<unsigned>(std::stoul(val));
        else if (k == "--out") out = val;
        else if (k == "--moves") with_moves = val != "0";
        else { std::fprintf(stderr, "argumen tidak dikenal: %s\n", k.c_str()); return 2; }
    }
    int B = 0, W = 0;
    if (cls.empty() || std::sscanf(cls.c_str(), "%dv%d", &B, &W) != 2 || out.empty()) {
        std::fprintf(stderr, "pakai: --class BvW --out file.csv [--db dir --samples n --seed s]\n");
        return 2;
    }
    const auto t0 = std::chrono::steady_clock::now();
    Tablebase tb(db);
    // Jalur optimal hanya turun ke kelas dengan bidak <= (B, W).
    for (int b = 1; b <= B; ++b)
        for (int w = 1; w <= W; ++w) tb.load_class(b, w);
    std::printf("%s: kelas <= %dv%d dimuat (%.1f s)\n", cls.c_str(), B, W, since(t0));
    std::fflush(stdout);

    const ClassDB& cdb = tb.at(B, W);
    const std::uint64_t n_states = cdb.index.states();
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<std::uint64_t> pick(0, n_states - 1);
    std::vector<std::uint64_t> ids(samples);
    for (auto& x : ids) x = pick(rng);

    std::vector<Row> rows(samples);
    std::vector<std::string> boards(samples);
    std::vector<int> sides(samples);
    std::vector<std::string> mvals(with_moves ? samples : 0);
#pragma omp parallel for schedule(dynamic, 256)
    for (long i = 0; i < samples; ++i) {
        const std::uint64_t s = ids[i];
        const Board b = cdb.index.rep_board(s / 2);
        const Piece player = (s % 2 == 0) ? BLACK : WHITE;
        const Value v = static_cast<Value>(cdb.value[s]);
        const int d = cdb.dist[s];
        sides[i] = player;
        boards[i] = to_compact(b);
        if (v == DRAW) { rows[i].value = 0; continue; }
        rows[i] = analyse(tb, b, player, v, d);
        if (with_moves) mvals[i] = move_values(tb, b, player);
    }

    std::FILE* f = std::fopen(out.c_str(), "w");
    std::fprintf(f, "class,board,side,value,dtw,n_legal,n_win,n_opt,opt_capture,all_opt_capture,"
                    "k,cheb,loops,steps,mover_capture,n_capture,n_win_capture%s\n", with_moves ? ",moves" : "");
    for (long i = 0; i < samples; ++i) {
        const Row& r = rows[i];
        std::fprintf(f, "%s,%s,%c,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d", cls.c_str(),
                     boards[i].c_str(), sides[i] == BLACK ? 'B' : 'W', r.value, r.dtw, r.n_legal,
                     r.n_win, r.n_opt, r.opt_capture, r.all_opt_capture, r.k, r.cheb, r.loops,
                     r.steps, r.mover_capture, r.n_capture, r.n_win_capture);
        if (with_moves) std::fprintf(f, ",%s", mvals[i].c_str());
        std::fputc('\n', f);
    }
    std::fclose(f);
    std::printf("%s: %ld sampel selesai dalam %.1f s -> %s\n", cls.c_str(), samples, since(t0),
                out.c_str());
    return 0;
}
