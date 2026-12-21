"""E3.3: endgame database C++ <= 6 bidak, dengan tiga verifikasi wajib (brief E3).

Pakai (dari root repo, setelah build engine):
    python engine/scripts/e3_3_run.py [--run-id E3.3-run01] [--max-pieces 6] [--seed 2026]
Output: research/results/<run-id>/
    build.csv            per kelas: keadaan wakil, lapis, waktu, puncak memori
    by_side_to_move.csv  statistik per kelas dan giliran atas SEMUA keadaan (bobot orbit)
    longest.json         satu posisi MENANG terjauh per kelas dan giliran
    consistency.csv      uji konsistensi per kelas
    progress.log         semua output C++
    run.json             config, commit, hardware, lulus?
File DB: engine/db/<b>v<w>.bin (tidak di-commit; dibangun ulang dengan perintah ini).

Syarat lulus:
  1. <= 4 bidak identik dengan database.py (E2), label dan DTW, posisi per posisi;
  2. uji konsistensi 0 gagal untuk semua keadaan wakil <= 6 bidak;
  3. cek silang dengan search maju (tanpa DB) pada sampel acak: 0 beda;
  4. statistik <= 4 bidak sama dengan research/results/E2-run01/by_side_to_move.csv.
"""

import argparse
import csv
import os
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))

from runinfo import run_info, write_json  # noqa: E402

TOOL = os.path.join(REPO, "engine", "build", "surakarta_retro")
DB = os.path.join(REPO, "engine", "db")
PYDB = os.path.join(REPO, "latihan", "representasi-1d", "db")
E2_SIDE = os.path.join(REPO, "research", "results", "E2-run01", "by_side_to_move.csv")


def run(log, args, label):
    """Jalankan alat C++, salin output ke terminal dan progress.log."""
    print(f"== {label}", flush=True)
    log.write(f"== {label}\n")
    t0 = time.time()
    proc = subprocess.Popen([TOOL] + args, stdout=subprocess.PIPE, text=True)
    for line in proc.stdout:
        print(line, end="", flush=True)
        log.write(line)
        log.flush()
    code = proc.wait()
    secs = round(time.time() - t0, 1)
    log.write(f"== {label}: exit {code}, {secs} s\n")
    return code == 0, secs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E3.3-run01")
    ap.add_argument("--max-pieces", type=int, default=6)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--samples", type=int, default=2000)
    ap.add_argument("--draw-samples", type=int, default=300)
    ap.add_argument("--max-dtw", type=int, default=9)
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    os.makedirs(DB, exist_ok=True)
    info = run_info(args.run_id, vars(args).copy())
    info["omp_threads"] = os.environ.get("OMP_NUM_THREADS", "semua (default OpenMP)")
    mp = str(args.max_pieces)
    steps = {}
    with open(os.path.join(out, "progress.log"), "w") as log:
        steps["build"] = run(log, ["build", "--max-pieces", mp, "--db", DB,
                                   "--csv", os.path.join(out, "build.csv")], "build")
        steps["compare_python"] = run(log, ["compare-python", "--max-pieces", str(min(4, args.max_pieces)),
                                            "--db", DB, "--pydb", PYDB], "C++ vs Python (E2)")
        steps["consistency"] = run(log, ["check", "--max-pieces", mp, "--db", DB,
                                         "--csv", os.path.join(out, "consistency.csv")], "konsistensi")
        steps["stats"] = run(log, ["stats", "--max-pieces", mp, "--db", DB,
                                   "--csv", os.path.join(out, "by_side_to_move.csv"),
                                   "--longest", os.path.join(out, "longest.json")], "statistik")
        steps["crosscheck"] = run(log, ["crosscheck", "--max-pieces", mp, "--db", DB,
                                        "--samples", str(args.samples),
                                        "--draw-samples", str(args.draw_samples),
                                        "--max-dtw", str(args.max_dtw), "--seed", str(args.seed)],
                                  "cek silang search maju")

    # statistik <= 4 bidak harus sama dengan E2
    with open(E2_SIDE) as f:
        e2 = {(r["class"], r["to_move"]): r for r in csv.DictReader(f)}
    with open(os.path.join(out, "by_side_to_move.csv")) as f:
        cpp = {(r["class"], r["to_move"]): r for r in csv.DictReader(f)}
    cols = ["states", "win", "draw", "loss", "longest_win_ply", "longest_loss_ply"]
    stats_diff = [k for k, r in e2.items() if k in cpp and any(int(r[c]) != int(cpp[k][c]) for c in cols)]
    print(f"statistik vs E2: {len(stats_diff)} baris beda dari {len(e2)}", flush=True)

    passed = all(ok for ok, _ in steps.values()) and not stats_diff
    info.update({"passed": passed, "steps": {k: {"ok": ok, "seconds": s} for k, (ok, s) in steps.items()},
                 "stats_vs_e2_diff": [list(k) for k in stats_diff]})
    write_json(os.path.join(out, "run.json"), info)
    print("E3.3", "LULUS" if passed else "GAGAL", "->", out, flush=True)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
