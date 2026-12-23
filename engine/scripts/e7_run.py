"""E7: aturan akhir Surakarta MiniZero disamakan dengan database K1 (pengaturan env_surakarta_draw_rules).

Pakai (dari root repo, MiniZero di cabang surakarta-k1-rules, DB E3.5 di engine/db):
    python engine/scripts/e7_run.py --minizero ../minizero [--run-id E7-run01]
                                    [--samples 20000] [--seed 2026] [--classes 3v3,4v4,5v3]

Langkah:
  1. Simpan patch MiniZero (cabang surakarta-k1-rules terhadap commit asal) ke folder hasil.
  2. Kompilasi engine/tools/minizero_rules.cpp dengan sumber MiniZero + engine kita.
  3. Skenario buatan: buntu, batas 50 ply, pengulangan, habis bidak (kedua aturan).
  4. Perft posisi acuan E1 dengan kedua aturan: MiniZero vs acuan engine kita; aturan asli juga
     harus sama dengan angka E7.1 (pengaturan baru default false tidak mengubah apa pun).
  5. Cek dengan DB: posisi MENANG/KALAH dimainkan di jalur optimal (harus selesai tepat DTW ply,
     pemenang benar, di kedua aturan); posisi SERI dimainkan dengan langkah yang mempertahankan
     seri (harus berakhir seri dengan aturan K1).
Output: research/results/<run-id>/ (progress.log, minizero_draw_rules.patch, perft.csv,
        scenarios.txt, dbcheck.txt, run.json).
"""

import argparse
import csv
import os
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))
sys.path.insert(0, os.path.dirname(__file__))
from runinfo import run_info, write_json  # noqa: E402
from e7_1_run import REFERENCES  # noqa: E402

TOOL_SRC = os.path.join(REPO, "engine", "tools", "minizero_rules.cpp")
SHIM = os.path.join(REPO, "engine", "third_party_shim")
DB = os.path.join(REPO, "engine", "db")
BASE_COMMIT = "06bcbef"
# Angka E7.1 (aturan asli, larangan mengulang) untuk posisi awal d4, d5.
E71_NO_REPEAT = {4: 110866, 5: 2563262}


def log(out, msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(out, "progress.log"), "a") as f:
        f.write(line + "\n")


def compile_tool(mz, exe):
    src = os.path.join(mz, "minizero")
    inc = [os.path.join(REPO, "engine", "include"), SHIM, f"{src}/environment/surakarta",
           f"{src}/environment/base", f"{src}/environment", f"{src}/config", f"{src}/utils"]
    eng = [os.path.join(REPO, "engine", "src", f) for f in ("board.cpp", "index.cpp", "retro.cpp")]
    files = [TOOL_SRC] + eng + [f"{src}/environment/surakarta/surakarta.cpp",
                                f"{src}/environment/base/base_env.cpp",
                                f"{src}/config/configuration.cpp",
                                f"{src}/config/configure_loader.cpp",
                                f"{src}/utils/random.cpp", f"{src}/utils/sgf_loader.cpp"]
    cmd = (["g++", "-std=c++20", "-O2", "-fopenmp", "-DSURAKARTA"] + [f"-I{i}" for i in inc]
           + files + ["-o", exe])
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minizero", default=os.path.join(REPO, "..", "minizero"))
    ap.add_argument("--run-id", default="E7-run01")
    ap.add_argument("--samples", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--classes", default="3v3,4v4,5v3")
    args = ap.parse_args()
    mz = os.path.abspath(args.minizero)
    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    info = run_info(args.run_id, vars(args))
    git = lambda *a: subprocess.run(["git", "-C", mz, *a], capture_output=True, text=True).stdout
    info["minizero_branch"] = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    info["minizero_commit"] = git("rev-parse", "--short", "HEAD").strip()
    info["minizero_dirty"] = bool(git("status", "--porcelain", "--", "minizero").strip())
    t0 = time.time()
    failed = False

    log(out, f"E7 mulai: MiniZero {info['minizero_branch']} @ {info['minizero_commit']}")
    with open(os.path.join(out, "minizero_draw_rules.patch"), "w") as f:
        f.write(git("diff", BASE_COMMIT, "--", "minizero"))
    log(out, "[1/4] patch MiniZero disimpan; kompilasi alat uji ...")
    exe = os.path.join(out, "minizero_rules")
    compile_tool(mz, exe)

    log(out, "[2/4] skenario buatan (kedua aturan)")
    res = subprocess.run([exe, "scenarios"], capture_output=True, text=True)
    with open(os.path.join(out, "scenarios.txt"), "w") as f:
        f.write(res.stdout)
    for line in res.stdout.strip().splitlines():
        log(out, "    " + line)
    failed |= res.returncode != 0

    log(out, "[3/4] perft posisi acuan E1: MiniZero vs acuan engine kita")
    rows = []
    for name, (board, counts) in REFERENCES.items():
        for rules in (0, 1):
            for d in range(1, len(counts) + 1):
                r = subprocess.run([exe, "perft", "--board", board, "--side", "B", "--depth", str(d),
                                    "--draw-rules", str(rules)], capture_output=True, text=True,
                                   check=True)
                mzv, ref = map(int, r.stdout.split())
                ok = mzv == ref
                if rules == 0 and name == "awal" and d in E71_NO_REPEAT:
                    ok &= mzv == E71_NO_REPEAT[d]
                if rules == 1 and d <= 4:
                    ok &= mzv == counts[d - 1]   # pengulangan baru mungkin muncul di ply 4
                rows.append({"posisi": name, "aturan": "K1" if rules else "asli", "depth": d,
                             "minizero": mzv, "acuan": ref, "e1_mentah": counts[d - 1], "ok": ok})
                log(out, f"    {name} aturan {'K1  ' if rules else 'asli'} d{d}: MiniZero {mzv:,} "
                         f"acuan {ref:,} (E1 mentah {counts[d - 1]:,}) {'OK' if ok else 'BEDA'}")
                failed |= not ok
    with open(os.path.join(out, "perft.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    log(out, f"[4/4] cek dengan DB: {args.samples:,} posisi per kelas ({args.classes})")
    lines = []
    for i, cls in enumerate(args.classes.split(",")):
        r = subprocess.run([exe, "dbcheck", "--db", DB, "--class", cls, "--samples",
                            str(args.samples), "--seed", str(args.seed + i)],
                           capture_output=True, text=True)
        lines.append(r.stdout.strip())
        log(out, "    " + r.stdout.strip())
        failed |= r.returncode != 0
    with open(os.path.join(out, "dbcheck.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")

    os.remove(exe)
    info["seconds"] = round(time.time() - t0, 1)
    info["passed"] = not failed
    write_json(os.path.join(out, "run.json"), info)
    log(out, f"E7 {'LULUS' if not failed else 'GAGAL'} dalam {time.time() - t0:.0f} s -> {out}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
