// Retrograde analysis (E3.3): endgame database dengan reduksi 8 simetri.
//
// Nilai dan jarak sama persis dengan latihan/representasi-1d/database.py:
//   value = WIN / LOSS / DRAW dilihat dari pemain yang giliran jalan
//   dist  = DTW dalam ply (termasuk tangkapan terakhir), 0 untuk DRAW
//   WIN-n  : ada langkah ke anak LOSS-(n-1)       (n = 1 + min)
//   LOSS-n : semua langkah ke anak WIN, terjauh n-1  (n = 1 + max)
//   sisanya (termasuk tanpa langkah sah) = DRAW; aturan 50 langkah diabaikan.
//
// Bedanya dengan Python: tiap lapis n tidak memindai semua keadaan. Kandidat
// diambil dari pendahulu (un-move: langkah biasa dibalik) keadaan berlabel di lapis
// n-1, ditambah "benih" dari tangkapan ke kelas yang lebih kecil yang dihitung
// sekali di awal. Kandidat KALAH dicek ulang dengan generator langkah maju.
#pragma once

#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "surakarta/board.hpp"
#include "surakarta/index.hpp"

namespace surakarta {

enum Value : std::uint8_t { DRAW = 0, WIN = 1, LOSS = 2 };

struct ClassDB {
    ClassDB(int b, int w, const std::string& reps_cache = "")
        : index(b, w, reps_cache), value(index.states(), DRAW), dist(index.states(), 0) {}
    ClassIndex index;
    std::vector<std::uint8_t> value;     // per keadaan wakil: 2 * rep_id + giliran
    std::vector<std::uint16_t> dist;
};

struct BuildStats {
    int layers = 0;
    double seconds = 0;
};

class Tablebase {
public:
    // Folder untuk file DB ({b}v{w}.bin) dan cache tabel wakil ({b}v{w}.reps).
    explicit Tablebase(std::string folder) : folder_(std::move(folder)) {}
    std::string class_path(int b, int w, const char* ext) const;
    bool on_disk(int b, int w) const;           // file DB kelas ini sudah ada?
    void load_class(int b, int w);
    void save_class(int b, int w) const;        // tulis ke file sementara lalu ganti nama
    void drop(int b, int w) { dbs_.erase({b, w}); }   // lepaskan dari RAM

    // Bangun satu kelas; semua kelas yang dicapai lewat tangkapan harus sudah ada.
    BuildStats build_class(int b, int w, bool verbose);

    bool has(int b, int w) const { return dbs_.count({b, w}) != 0; }
    const ClassDB& at(int b, int w) const { return *dbs_.at({b, w}); }

    // Nilai keadaan apa pun (posisi + giliran) dengan <= max bidak.
    // Pemain giliran tanpa bidak -> LOSS 0, seperti database.lookup.
    std::pair<Value, int> lookup(const Board& board, Piece player) const;

    // Hitung ulang satu keadaan dari anak-anaknya (dipakai uji konsistensi).
    std::pair<Value, int> recompute(const Board& board, Piece player) const;

    // Format file {b}v{w}.bin: nilai (1 byte per keadaan wakil), lalu jarak (2 byte LE).
    void load(int max_pieces);                  // semua kelas b, w >= 1, b + w <= max

private:
    std::string folder_;
    std::map<std::pair<int, int>, std::unique_ptr<ClassDB>> dbs_;
};

}  // namespace surakarta
