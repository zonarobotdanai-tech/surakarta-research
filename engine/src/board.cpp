#include "surakarta/board.hpp"

#include <algorithm>
#include <stdexcept>

namespace surakarta {

namespace {

int to_index(int row, int col) { return row * SIZE + col; }
bool in_board(int row, int col) { return 0 <= row && row < SIZE && 0 <= col && col < SIZE; }

// Lintasan k (1 dalam, 2 luar) dengan a = k, b = 5 - k:
//   0-5  baris a ke kanan | 6-11 kolom b ke bawah |
//   12-17 baris b ke kiri | 18-23 kolom a ke atas
std::array<std::uint8_t, CIRCUIT_LEN> build_circuit(int k) {
    const int a = k, b = SIZE - 1 - k;
    std::array<std::uint8_t, CIRCUIT_LEN> c{};
    int i = 0;
    for (int col = 0; col < SIZE; ++col) c[i++] = to_index(a, col);
    for (int row = 0; row < SIZE; ++row) c[i++] = to_index(row, b);
    for (int col = SIZE - 1; col >= 0; --col) c[i++] = to_index(b, col);
    for (int row = SIZE - 1; row >= 0; --row) c[i++] = to_index(row, a);
    return c;
}

Tables make_tables() {
    Tables t;
    for (int i = 0; i < N; ++i) {
        const int r = i / SIZE, c = i % SIZE;
        for (int dr = -1; dr <= 1; ++dr)
            for (int dc = -1; dc <= 1; ++dc)
                if ((dr != 0 || dc != 0) && in_board(r + dr, c + dc))
                    t.neighbors[i].push_back(static_cast<std::uint8_t>(to_index(r + dr, c + dc)));
        std::sort(t.neighbors[i].begin(), t.neighbors[i].end());
    }
    t.circuits[0] = build_circuit(1);
    t.circuits[1] = build_circuit(2);
    for (int k = 0; k < 2; ++k)
        for (int p = 0; p < CIRCUIT_LEN; ++p)
            t.occurrences[t.circuits[k][p]].push_back(
                {static_cast<std::uint8_t>(k), static_cast<std::uint8_t>(p)});
    return t;
}

}  // namespace

const Tables& tables() {
    static const Tables t = make_tables();   // dibuat sekali, saat pertama dipakai
    return t;
}

Board empty_board() {
    Board b{};
    b.fill(EMPTY);
    return b;
}

Board initial_board() {
    Board b = empty_board();
    for (int i = 0; i < 2 * SIZE; ++i) b[i] = WHITE;           // baris 0-1
    for (int i = 4 * SIZE; i < N; ++i) b[i] = BLACK;           // baris 4-5
    return b;
}

int count(const Board& b, Piece p) {
    return static_cast<int>(std::count(b.begin(), b.end(), static_cast<std::uint8_t>(p)));
}

Piece winner(const Board& b) {
    if (count(b, WHITE) == 0) return BLACK;
    if (count(b, BLACK) == 0) return WHITE;
    return EMPTY;
}

void normal_moves(const Board& b, Piece player, std::vector<Move>& out) {
    const Tables& t = tables();
    for (int frm = 0; frm < N; ++frm) {
        if (b[frm] != player) continue;
        for (std::uint8_t to : t.neighbors[frm])
            if (b[to] == EMPTY) out.push_back({static_cast<std::uint8_t>(frm), to});
    }
}

void capture_moves(const Board& b, Piece player, std::vector<Move>& out) {
    const Tables& t = tables();
    const Piece enemy = opponent(player);
    const std::size_t start_size = out.size();
    for (int frm = 0; frm < N; ++frm) {
        if (b[frm] != player) continue;
        // Setiap kemunculan petak asal di setiap lintasan adalah titik berangkat.
        for (auto [k, start] : t.occurrences[frm]) {
            const auto& circuit = t.circuits[k];
            for (int dir : {1, -1}) {
                int p = start, loops = 0;
                for (int step = 0; step < CIRCUIT_LEN; ++step) {
                    if (passes_loop(p, dir)) ++loops;
                    p = (p + dir + CIRCUIT_LEN) % CIRCUIT_LEN;
                    const int target = circuit[p];
                    if (target == frm || b[target] == EMPTY) continue;   // jalan terus
                    if (b[target] == enemy && loops > 0)
                        out.push_back({static_cast<std::uint8_t>(frm),
                                       static_cast<std::uint8_t>(target)});
                    break;                     // bidak pertama: berhenti
                }
            }
        }
    }
    // Tangkapan yang sama bisa dicapai lewat jalur berbeda: urutkan, buang duplikat.
    std::sort(out.begin() + start_size, out.end());
    out.erase(std::unique(out.begin() + start_size, out.end()), out.end());
}

std::vector<Move> legal_moves(const Board& b, Piece player) {
    std::vector<Move> moves;
    normal_moves(b, player, moves);
    capture_moves(b, player, moves);
    return moves;
}

Board apply_move(const Board& b, Move m) {
    Board out = b;
    out[m.to] = b[m.from];
    out[m.from] = EMPTY;
    return out;
}

std::uint64_t perft(const Board& b, Piece player, int depth) {
    if (depth == 0) return 1;
    if (winner(b) != EMPTY) return 0;
    std::uint64_t total = 0;
    for (const Move& m : legal_moves(b, player))
        total += perft(apply_move(b, m), opponent(player), depth - 1);
    return total;
}

std::string to_compact(const Board& b) {
    std::string s(N, '.');
    for (int i = 0; i < N; ++i) s[i] = b[i] == BLACK ? 'B' : b[i] == WHITE ? 'W' : '.';
    return s;
}

Board from_compact(const std::string& s) {
    if (s.size() != static_cast<std::size_t>(N))
        throw std::invalid_argument("papan harus 36 karakter");
    Board b = empty_board();
    for (int i = 0; i < N; ++i) {
        switch (s[i]) {
            case '.': b[i] = EMPTY; break;
            case 'B': b[i] = BLACK; break;
            case 'W': b[i] = WHITE; break;
            default: throw std::invalid_argument("karakter tidak dikenal");
        }
    }
    return b;
}

std::string to_string(const Board& b) {
    std::string s;
    for (int r = 0; r < SIZE; ++r) {
        for (int c = 0; c < SIZE; ++c) {
            const std::uint8_t x = b[r * SIZE + c];
            s += x == BLACK ? 'B' : x == WHITE ? 'W' : '.';
            if (c + 1 < SIZE) s += ' ';
        }
        if (r + 1 < SIZE) s += '\n';
    }
    return s;
}

}  // namespace surakarta
