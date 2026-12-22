"""E7.1: generator langkah Surakarta MiniZero vs generator langkah kita (E1/E3.1).

Pakai (dari root repo, setelah build engine):
    python engine/scripts/e7_1_run.py --minizero ../minizero [--run-id E7.1-run01]
                                      [--seed 2026] [--random 100000] [--games 1000]

Langkah:
  1. Kompilasi engine/tools/minizero_movegen.cpp dengan sumber MiniZero apa adanya.
  2. Perft posisi acuan E1 (awal 1..5, B 1..3, M 1..3): mentah dan aturan MiniZero
     (larangan mengulang posisi) dibandingkan dengan angka acuan.
  3. Daftar langkah pada posisi acak + posisi dari permainan acak: MiniZero harus
     SAMA PERSIS dengan surakarta_movegen_dump (yang sudah identik dengan Python, E3.1).
Output: research/results/<run-id>/ (progress.log, perft.csv, crosscheck.json, run.json).
"""

import argparse
import csv
import os
import random
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))
from runinfo import run_info, write_json  # noqa: E402

DUMP = os.path.join(REPO, "engine", "build", "surakarta_movegen_dump")
TOOL_SRC = os.path.join(REPO, "engine", "tools", "minizero_movegen.cpp")
SHIM = os.path.join(REPO, "engine", "third_party_shim")

# Angka acuan E1 (RESEARCH_BRIEF, research/results/E1-run01/perft.csv). Pihak jalan: B.
REFERENCES = {
    "awal": ("WWWWWWWWWWWW............BBBBBBBBBBBB", [16, 256, 5382, 111122, 2572484]),
    "B": ("......B..W" + "." * 26, [6, 44, 247]),
    "M": (None, [25, 603, 14580]),
}


def board_from(black, white):
    b = ["."] * 36
    for r, c in black:
        b[r * 6 + c] = "B"
    for r, c in white:
        b[r * 6 + c] = "W"
    return "".join(b)


REFERENCES["B"] = (board_from([(1, 0)], [(1, 3)]), REFERENCES["B"][1])
REFERENCES["M"] = (board_from([(4, 0), (4, 2), (3, 3), (5, 4)], [(1, 1), (2, 2), (1, 4)]),
                   REFERENCES["M"][1])


def log(out, msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(out, "progress.log"), "a") as f:
        f.write(line + "\n")


def compile_tool(mz, exe):
    src = os.path.join(mz, "minizero")
    inc = [SHIM, f"{src}/environment/surakarta", f"{src}/environment/base",
           f"{src}/environment", f"{src}/config", f"{src}/utils"]
    files = [TOOL_SRC, f"{src}/environment/surakarta/surakarta.cpp",
             f"{src}/environment/base/base_env.cpp", f"{src}/config/configuration.cpp",
             f"{src}/config/configure_loader.cpp", f"{src}/utils/random.cpp",
             f"{src}/utils/sgf_loader.cpp"]
    cmd = ["g++", "-std=c++17", "-O2", "-DSURAKARTA"] + [f"-I{i}" for i in inc] + files + ["-o", exe]
    subprocess.run(cmd, check=True)


def random_position(rng):
    b, w = rng.randint(1, 12), rng.randint(1, 12)
    cells = rng.sample(range(36), b + w)
    p = ["."] * 36
    for i in cells[:b]:
        p[i] = "B"
    for i in cells[b:]:
        p[i] = "W"
    return "".join(p), rng.choice("BW")


def parse(line):
    return sorted(tuple(map(int, m.split("-"))) for m in line.split()) if line else []


def game_positions(rng, n_games, max_ply=300):
    """Posisi dari permainan acak, langkah dipilih dengan generator kita (dump per ply)."""
    out = []
    dump = subprocess.Popen([DUMP], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                            bufsize=1)
    for _ in range(n_games):
        board, side = list(REFERENCES["awal"][0]), "B"
        for _ in range(max_ply):
            s = "".join(board)
            out.append((s, side))
            dump.stdin.write(f"{s} {side}\n")
            dump.stdin.flush()
            moves = parse(dump.stdout.readline().strip())
            if not moves:
                break
            f, t = rng.choice(moves)
            board[t], board[f] = board[f], "."
            if "B" not in board or "W" not in board:
                break
            side = "W" if side == "B" else "B"
    dump.stdin.close()
    dump.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minizero", required=True, help="folder clone rlglab/minizero")
    ap.add_argument("--run-id", default="E7.1-run01")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--random", type=int, default=100000)
    ap.add_argument("--games", type=int, default=1000)
    args = ap.parse_args()

    mz = os.path.abspath(args.minizero)
    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "progress.log"), "w").close()
    config = vars(args).copy()
    config["minizero"] = mz
    info = run_info(args.run_id, config)
    info["minizero_commit"] = subprocess.run(["git", "-C", mz, "rev-parse", "HEAD"],
                                             capture_output=True, text=True).stdout.strip()
    info["minizero_dirty"] = bool(subprocess.run(["git", "-C", mz, "status", "--porcelain"],
                                                 capture_output=True, text=True).stdout.strip())
    t0 = time.time()

    exe = os.path.join(REPO, "engine", "build", "minizero_movegen")
    log(out, f"Langkah 1/3: kompilasi MiniZero Surakarta (commit {info['minizero_commit'][:7]})")
    compile_tool(mz, exe)

    log(out, "Langkah 2/3: perft posisi acuan E1")
    rows, perft_ok = [], True
    for name, (board, counts) in REFERENCES.items():
        for d, expected in enumerate(counts, start=1):
            t = time.time()
            raw, mzl = map(int, subprocess.run([exe, "perft", "--board", board, "--side", "B",
                                                "--depth", str(d)], capture_output=True,
                                               text=True, check=True).stdout.split())
            ok = raw == expected
            perft_ok &= ok
            rows.append({"position": name, "depth": d, "expected": expected, "minizero_raw": raw,
                         "raw_ok": ok, "minizero_no_repeat": mzl,
                         "removed_by_repeat_rule": expected - mzl,
                         "seconds": round(time.time() - t, 2)})
            log(out, f"  {name} d={d}: acuan {expected:,}  MiniZero mentah {raw:,} "
                     f"{'OK' if ok else 'BEDA'}  | dengan larangan ulang {mzl:,}")
    with open(os.path.join(out, "perft.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    log(out, f"Langkah 3/3: daftar langkah, {args.random:,} posisi acak + {args.games:,} permainan acak")
    rng = random.Random(args.seed)
    positions = [random_position(rng) for _ in range(args.random)]
    positions += game_positions(rng, args.games)
    stdin = "".join(f"{b} {s}\n" for b, s in positions)
    ours = subprocess.run([DUMP], input=stdin, capture_output=True, text=True, check=True)
    theirs = subprocess.run([exe, "dump"], input=stdin, capture_output=True, text=True, check=True)
    ours_l = ours.stdout.split("\n")[:len(positions)]
    theirs_l = theirs.stdout.split("\n")[:len(positions)]
    mismatches, n_moves, n_caps = [], 0, 0
    for (b, s), a, m in zip(positions, ours_l, theirs_l):
        pa, pm = parse(a), parse(m)
        n_moves += len(pa)
        n_caps += sum(1 for _, t in pa if b[t] != ".")
        if pa != pm:
            mismatches.append({"board": b, "side": s,
                               "only_ours": sorted(set(pa) - set(pm))[:20],
                               "only_minizero": sorted(set(pm) - set(pa))[:20]})
    result = {"positions": len(positions), "random_positions": args.random,
              "game_positions": len(positions) - args.random, "moves_compared": n_moves,
              "captures_compared": n_caps, "mismatches": len(mismatches),
              "examples": mismatches[:20], "perft_raw_passed": perft_ok,
              "seconds": round(time.time() - t0, 1)}
    write_json(os.path.join(out, "crosscheck.json"), result)
    log(out, f"  {len(positions):,} posisi, {n_moves:,} langkah ({n_caps:,} tangkapan): "
             f"{len(mismatches)} beda")

    passed = perft_ok and not mismatches
    info.update({"passed": passed, "total_seconds": result["seconds"],
                 "notes": ["Boost iostreams diganti stub (engine/third_party_shim) karena tidak "
                           "terpasang di host; fungsi gzip MiniZero tidak dipakai di sini dan "
                           "stub menghentikan program jika dipanggil.",
                           "Pembanding: aturan gerak/tangkap saja. Aturan akhir MiniZero "
                           "(bidak terbanyak menang) dan larangan mengulang posisi dicatat "
                           "terpisah, tidak dihitung sebagai beda."]})
    write_json(os.path.join(out, "run.json"), info)
    log(out, f"{args.run_id} {'LULUS' if passed else 'GAGAL'} -> {out}")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
