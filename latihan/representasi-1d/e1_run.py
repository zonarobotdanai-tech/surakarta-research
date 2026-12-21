"""E1: verifikasi engine (RESEARCH_BRIEF bagian 2, E1).

Pakai:  python e1_run.py [--run-id E1-run01] [--seed 2026]
Output: research/results/<run-id>/{run.json, perft.csv, random_games.json}
Berhasil jika semua angka perft cocok persis dengan angka acuan.
"""

import argparse
import csv
import os
import random
import time

from papan import BLACK, EMPTY, WHITE, build_neighbors, initial_position
from perft import perft, random_game
from runinfo import peak_rss_mb, run_info, write_json
from tangkapan import build_circuit

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def posisi(hitam, putih):
    p = [EMPTY] * 36
    for r, c in hitam:
        p[r * 6 + c] = BLACK
    for r, c in putih:
        p[r * 6 + c] = WHITE
    return tuple(p)


# Angka acuan (RESEARCH_BRIEF E1): posisi -> daftar perft(1), perft(2), ...
REFERENCE = {
    "awal": (initial_position(), [16, 256, 5382, 111122, 2572484]),
    "B": (posisi([(1, 0)], [(1, 3)]), [6, 44, 247]),
    "M": (posisi([(4, 0), (4, 2), (3, 3), (5, 4)], [(1, 1), (2, 2), (1, 4)]),
          [25, 603, 14580]),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E1-run01")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--games", type=int, default=1000)
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    nb = build_neighbors()
    circuits = [build_circuit(1), build_circuit(2)]

    rows, all_ok = [], True
    for name, (pos, expected) in REFERENCE.items():
        for depth, want in enumerate(expected, start=1):
            t0 = time.time()
            got = perft(pos, BLACK, depth, nb, circuits)
            ok = got == want
            all_ok &= ok
            rows.append({"position": name, "depth": depth, "expected": want,
                         "got": got, "ok": ok, "seconds": round(time.time() - t0, 3)})
            print(f"{name:>5} perft({depth}) = {got:>9}  acuan {want:>9}  "
                  f"{'OK' if ok else 'BEDA'}")

    with open(os.path.join(out, "perft.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    rng = random.Random(args.seed)
    t0 = time.time()
    games = [random_game(rng, nb, circuits) for _ in range(args.games)]
    summary = {
        "games": args.games,
        "reasons": {k: sum(g["reason"] == k for g in games)
                    for k in ("capture-all", "no-moves", "max-ply")},
        "black_wins": sum(g["winner"] == BLACK for g in games),
        "white_wins": sum(g["winner"] == WHITE for g in games),
        "mean_ply": sum(g["ply"] for g in games) / len(games),
        "seconds": round(time.time() - t0, 2),
    }
    write_json(os.path.join(out, "random_games.json"), summary)

    info = run_info(args.run_id, {"seed": args.seed, "games": args.games})
    info.update({"passed": all_ok, "peak_rss_mb": round(peak_rss_mb(), 1)})
    write_json(os.path.join(out, "run.json"), info)
    print("random games:", summary)
    print("E1", "LULUS" if all_ok else "GAGAL", "->", out)


if __name__ == "__main__":
    main()
