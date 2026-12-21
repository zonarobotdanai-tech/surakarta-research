"""E3.3/E3.4: endgame database C++ (<= 6 bidak di E3.3, <= 7 di E3.4), dengan tiga verifikasi wajib (brief E3).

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
  4. statistik per kelas sama dengan run acuan (E2-run01, E3.3-run01) untuk kelas yang sama.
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
# statistik acuan dari run sebelumnya; baris kelas yang sama harus identik
REFERENCES = ["E2-run01", "E3.3-run01", "E3.4-run01"]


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
    ap.add_argument("--resume", action="store_true",
                    help="kelas yang file DB-nya sudah ada di engine/db dimuat, tidak dibangun ulang")
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    os.makedirs(DB, exist_ok=True)
    info = run_info(args.run_id, vars(args).copy())
    info["omp_threads"] = os.environ.get("OMP_NUM_THREADS", "semua (default OpenMP)")
    mp = str(args.max_pieces)
    steps = {}
    with open(os.path.join(out, "progress.log"), "w") as log:
        steps["build"] = run(log, ["build", "--max-pieces", mp, "--db", DB, "--resume", str(int(args.resume)),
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

    # statistik harus sama dengan run acuan untuk kelas yang ada di keduanya
    with open(os.path.join(out, "by_side_to_move.csv")) as f:
        cpp = {(r["class"], r["to_move"]): r for r in csv.DictReader(f)}
    cols = ["states", "win", "draw", "loss", "longest_win_ply", "longest_loss_ply"]
    stats_diff, stats_compared = [], {}
    for ref in REFERENCES:
        path = os.path.join(REPO, "research", "results", ref, "by_side_to_move.csv")
        if ref == args.run_id or not os.path.exists(path):
            continue
        with open(path) as f:
            rows = {(r["class"], r["to_move"]): r for r in csv.DictReader(f)}
        common = [k for k in rows if k in cpp]
        diff = [[ref] + list(k) for k in common if any(int(rows[k][c]) != int(cpp[k][c]) for c in cols)]
        stats_diff += diff
        stats_compared[ref] = len(common)
        print(f"statistik vs {ref}: {len(diff)} baris beda dari {len(common)}", flush=True)

    passed = all(ok for ok, _ in steps.values()) and not stats_diff
    info.update({"passed": passed, "steps": {k: {"ok": ok, "seconds": s} for k, (ok, s) in steps.items()},
                 "stats_compared_rows": stats_compared, "stats_diff": stats_diff})
    write_json(os.path.join(out, "run.json"), info)
    print(args.run_id, "LULUS" if passed else "GAGAL", "->", out, flush=True)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
