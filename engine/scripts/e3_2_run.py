"""E3.2: verifikasi indexing C++ (penuh + simetri).

Pakai (dari root repo, setelah build engine):
    python engine/scripts/e3_2_run.py [--run-id E3.2-run01] [--max-pieces 6]
                                      [--seed 2026] [--samples 50000]
Output: research/results/<run-id>/
    classes.csv     per kelas: bolak-balik dan invariansi simetri (dari C++)
    compare.json    indeks C++ vs Python; jumlah wakil C++ vs Burnside E4
    run.json        config, commit, hardware, lulus?
    progress.log    output C++ selama berjalan

Tiga syarat lulus:
  1. indeks keadaan penuh C++ == indexing.state_index Python, untuk sampel acak
     posisi dengan 1..12 bidak per pihak;
  2. C++ verify: bolak-balik dan invariansi simetri 0 gagal untuk semua kelas;
  3. jumlah wakil per kelas == angka Burnside di research/results/E4-run01/projection.csv.
"""

import argparse
import csv
import json
import os
import random
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))

from indexing import state_index  # noqa: E402
from papan import BLACK, EMPTY, WHITE  # noqa: E402
from runinfo import peak_rss_mb, run_info, write_json  # noqa: E402

TOOL = os.path.join(REPO, "engine", "build", "surakarta_index")
E4_PROJECTION = os.path.join(REPO, "research", "results", "E4-run01", "projection.csv")
CHAR = {EMPTY: ".", BLACK: "B", WHITE: "W"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E3.2-run01")
    ap.add_argument("--max-pieces", type=int, default=6)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--samples", type=int, default=50000)
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    info = run_info(args.run_id, vars(args).copy())
    t0 = time.time()

    # 1. indeks penuh C++ vs Python
    rng = random.Random(args.seed)
    samples = []
    for _ in range(args.samples):
        b, w = rng.randint(1, 12), rng.randint(1, 12)
        cells = rng.sample(range(36), b + w)
        p = [EMPTY] * 36
        for i in cells[:b]:
            p[i] = BLACK
        for i in cells[b:]:
            p[i] = WHITE
        samples.append((tuple(p), rng.choice((BLACK, WHITE))))
    stdin = "".join(f"{''.join(CHAR[x] for x in p)} {'B' if s == BLACK else 'W'}\n"
                    for p, s in samples)
    cpp = subprocess.run([TOOL, "dump"], input=stdin, capture_output=True, text=True, check=True)
    cpp_idx = [int(x) for x in cpp.stdout.split()]
    index_mismatch = sum(1 for (p, s), c in zip(samples, cpp_idx) if state_index(p, s) != c)
    print(f"indeks C++ vs Python: {index_mismatch} beda dari {len(samples):,} posisi", flush=True)

    # 2. verify C++ untuk semua kelas, progres langsung ke progress.log
    classes_csv = os.path.join(out, "classes.csv")
    with open(os.path.join(out, "progress.log"), "w") as log:
        proc = subprocess.Popen([TOOL, "verify", "--max-pieces", str(args.max_pieces),
                                 "--csv", classes_csv], stdout=subprocess.PIPE, text=True)
        for line in proc.stdout:
            print(line, end="", flush=True)
            log.write(line)
            log.flush()
        verify_ok = proc.wait() == 0

    # 3. jumlah wakil C++ vs Burnside E4
    with open(E4_PROJECTION) as f:
        burnside = {r["class"]: int(r["orbits"]) for r in csv.DictReader(f)}
    with open(classes_csv) as f:
        cpp_rows = list(csv.DictReader(f))
    orbit_mismatch = [r["class"] for r in cpp_rows
                      if int(r["rep_states"]) != burnside.get(r["class"], -1)]
    print(f"jumlah wakil vs Burnside E4: {len(orbit_mismatch)} kelas beda "
          f"dari {len(cpp_rows)}", flush=True)

    compare = {"index_samples": len(samples), "index_mismatches": index_mismatch,
               "classes_checked": len(cpp_rows), "orbit_mismatches": orbit_mismatch,
               "total_states": sum(int(r["states"]) for r in cpp_rows),
               "total_rep_states": sum(int(r["rep_states"]) for r in cpp_rows)}
    write_json(os.path.join(out, "compare.json"), compare)
    passed = index_mismatch == 0 and verify_ok and not orbit_mismatch
    info.update({"passed": passed, "total_seconds": round(time.time() - t0, 1),
                 "peak_rss_mb_python": round(peak_rss_mb(), 1)})
    write_json(os.path.join(out, "run.json"), info)
    print("E3.2", "LULUS" if passed else "GAGAL", "->", out, flush=True)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
