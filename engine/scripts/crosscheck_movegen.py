"""E3.1: cek silang generator langkah C++ dengan implementasi Python acuan.

Pakai (dari root repo, setelah build engine):
    python engine/scripts/crosscheck_movegen.py [--run-id E3.1-run01] [--seed 2026]
                                                [--random 20000] [--games 300]

Posisi yang dibandingkan:
  - acak: jumlah bidak 1..12 per pihak, letak acak, giliran acak
  - dari permainan acak (Python random_game): posisi yang realistis
Untuk setiap posisi, daftar langkah sah (urut) dari C++ harus SAMA PERSIS
dengan all_moves() Python. Output: research/results/<run-id>/.
"""

import argparse
import json
import os
import random
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))

from papan import BLACK, EMPTY, WHITE, apply_move, build_neighbors, initial_position  # noqa: E402
from tangkapan import all_moves, build_circuit, opponent  # noqa: E402

sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))
from runinfo import run_info, write_json  # noqa: E402

DUMP = os.path.join(REPO, "engine", "build", "surakarta_movegen_dump")
PERFT = os.path.join(REPO, "engine", "build", "surakarta_perft")
CHAR = {EMPTY: ".", BLACK: "B", WHITE: "W"}


def compact(pos):
    return "".join(CHAR[x] for x in pos)


def random_position(rng):
    b, w = rng.randint(1, 12), rng.randint(1, 12)
    cells = rng.sample(range(36), b + w)
    p = [EMPTY] * 36
    for i in cells[:b]:
        p[i] = BLACK
    for i in cells[b:]:
        p[i] = WHITE
    return tuple(p), rng.choice((BLACK, WHITE))


def game_positions(rng, nb, circuits, max_ply=300):
    """Semua posisi yang dilewati satu permainan acak."""
    pos, player, out = initial_position(), BLACK, []
    for _ in range(max_ply):
        out.append((pos, player))
        moves = all_moves(pos, player, nb, circuits)
        if not moves:
            break
        f, t = rng.choice(moves)
        pos = apply_move(pos, f, t)
        if EMPTY not in pos or (BLACK not in pos) or (WHITE not in pos):
            break
        player = opponent(player)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E3.1-run01")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--random", type=int, default=20000)
    ap.add_argument("--games", type=int, default=300)
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    info = run_info(args.run_id, vars(args).copy())
    t0 = time.time()

    # 1. perft C++ terhadap angka acuan
    perft = subprocess.run([PERFT], capture_output=True, text=True)
    with open(os.path.join(out, "perft.txt"), "w") as f:
        f.write(perft.stdout)
    print(perft.stdout, end="", flush=True)

    # 2. posisi untuk dibandingkan
    rng = random.Random(args.seed)
    nb = build_neighbors()
    circuits = [build_circuit(1), build_circuit(2)]
    positions = [random_position(rng) for _ in range(args.random)]
    for _ in range(args.games):
        positions += game_positions(rng, nb, circuits)
    print(f"membandingkan {len(positions):,} posisi ...", flush=True)

    # 3. C++ sekaligus untuk semua posisi
    stdin = "".join(f"{compact(p)} {'B' if s == BLACK else 'W'}\n" for p, s in positions)
    cpp = subprocess.run([DUMP], input=stdin, capture_output=True, text=True, check=True)
    cpp_lines = cpp.stdout.split("\n")[:len(positions)]

    # 4. bandingkan dengan Python
    mismatches, n_moves, n_captures = [], 0, 0
    for (p, s), line in zip(positions, cpp_lines):
        py = sorted(all_moves(p, s, nb, circuits))
        n_moves += len(py)
        n_captures += sum(1 for _, t in py if p[t] != EMPTY)
        cc = sorted(tuple(map(int, m.split("-"))) for m in line.split()) if line else []
        if py != cc:
            mismatches.append({"board": compact(p), "side": "B" if s == BLACK else "W",
                               "python": py[:40], "cpp": cc[:40]})
    result = {
        "positions": len(positions), "random_positions": args.random,
        "game_positions": len(positions) - args.random,
        "moves_compared": n_moves, "captures_compared": n_captures,
        "mismatches": len(mismatches), "examples": mismatches[:10],
        "perft_passed": perft.returncode == 0,
        "seconds": round(time.time() - t0, 1),
    }
    write_json(os.path.join(out, "crosscheck.json"), result)
    passed = perft.returncode == 0 and not mismatches
    info.update({"passed": passed, "compiler": "g++ (lihat engine/CMakeLists.txt), Release",
                 "total_seconds": result["seconds"]})
    write_json(os.path.join(out, "run.json"), info)
    print(f"{len(positions):,} posisi, {n_moves:,} langkah ({n_captures:,} tangkapan): "
          f"{len(mismatches)} beda", flush=True)
    print("E3.1", "LULUS" if passed else "GAGAL", "->", out, flush=True)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
