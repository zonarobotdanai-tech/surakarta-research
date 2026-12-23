"""E10: distribusi kategori taktik penentu (lokal vs non-lokal) dari database <= 8 bidak.

Pakai (dari root repo, setelah build engine dan DB E3.5 ada di engine/db):
    python engine/scripts/e10_run.py [--run-id E10-run01] [--samples 500000] [--seed 2026]
                                     [--classes 3v3,4v3,4v4,5v3,6v2]

Untuk setiap kelas, surakarta_e10 mengambil sampel acak keadaan wakil (seragam atas
keadaan wakil, bukan atas semua keadaan; posisi simetris sedikit lebih sering terambil),
lalu untuk posisi MENANG/KALAH mengikuti jalur optimal sampai pihak yang menang menangkap
(tangkapan penentu) dan mencatat geometrinya: jarak papan (Chebyshev), jumlah loop,
panjang lintasan, dan ply ke berapa terjadi. Lihat engine/tools/e10_categories.cpp.

Output: research/results/<run-id>/
  progress.log, run.json, summary.json, summary.md
  samples/<kelas>.csv.gz  (data mentah per sampel; tidak di-commit, dibuat ulang dengan seed)
"""

import argparse
import collections
import csv
import gzip
import json
import os
import shutil
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "latihan", "representasi-1d"))
from runinfo import run_info, write_json  # noqa: E402

TOOL = os.path.join(REPO, "engine", "build", "surakarta_e10")
DB = os.path.join(REPO, "engine", "db")

DTW_BINS = [(1, 1), (2, 5), (6, 11), (12, 19), (20, 99)]


def log(out, msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(out, "progress.log"), "a") as f:
        f.write(line + "\n")


def dtw_bin(d):
    for lo, hi in DTW_BINS:
        if lo <= d <= hi:
            return f"{lo}-{hi}" if lo != hi else f"{lo}"
    return "?"


def pct(n, total):
    return 100.0 * n / total if total else 0.0


def categories(r):
    """Kandidat definisi non-lokal untuk satu baris MENANG/KALAH dengan tangkapan penentu."""
    cheb, loops, k = int(r["cheb"]), int(r["loops"]), int(r["k"])
    return {
        "D1_cheb>=3": cheb >= 3,
        "D1_cheb>=4": cheb >= 4,
        "D2_loops>=2": loops >= 2,
        "D1orD2": cheb >= 3 or loops >= 2,
        "delayed_k>=2": k >= 2,
    }


def ladder_groups(r):
    """Kelompok "ladder" untuk posisi MENANG.

    ladder        : SEMUA langkah menang adalah langkah biasa, dan tangkapan penentu non-lokal.
    ladder_godaan : ladder, dan ada tangkapan legal (semuanya bukan langkah menang).
    ladder_lama   : definisi E10-run01 (langkah optimal pertama biasa, tangkapan penentu non-lokal).
    """
    nonlocal_ = categories(r)["D1orD2"]
    all_quiet = int(r["n_win_capture"]) == 0
    ladder = all_quiet and nonlocal_
    return {"ladder": ladder,
            "ladder_godaan": ladder and int(r["n_capture"]) > 0,
            "ladder_lama": r["opt_capture"] == "0" and nonlocal_}


def summarise(rows):
    """Ringkasan untuk satu kelas: distribusi dan ukuran kandidat kategori."""
    s = {"n": len(rows)}
    s["value"] = dict(collections.Counter({"0": "draw", "1": "win", "2": "loss"}[r["value"]]
                                          for r in rows))
    for val, name in (("1", "win"), ("2", "loss")):
        sub = [r for r in rows if r["value"] == val and int(r["k"]) >= 0]
        n = len(sub)
        d = {"n": n}
        for key in ("cheb", "loops"):
            c = collections.Counter(int(r[key]) for r in sub)
            d[key] = {str(x): round(pct(c[x], n), 2) for x in sorted(c)}
        c = collections.Counter(min(int(r["steps"]), 24) for r in sub)
        d["steps"] = {str(x): round(pct(c[x], n), 2) for x in sorted(c)}
        kb = collections.Counter("0" if int(r["k"]) == 0 else "1-2" if int(r["k"]) <= 2
                                 else "3-6" if int(r["k"]) <= 6 else "7+" for r in sub)
        d["k"] = {x: round(pct(kb[x], n), 2) for x in ("0", "1-2", "3-6", "7+")}
        cats = collections.Counter()
        for r in sub:
            for name_c, ok in categories(r).items():
                cats[name_c] += ok
        d["categories_pct"] = {x: round(pct(cats[x], n), 2) for x in cats}
        if val == "1":
            d["opt_move_quiet_pct"] = round(pct(sum(r["opt_capture"] == "0" for r in sub), n), 2)
            d["unique_win_move_pct"] = round(pct(sum(r["n_win"] == "1" for r in sub), n), 2)
            # Sel stratifikasi untuk perbandingan H1: DTW x (langkah menang unik?) x D1orD2
            cells = collections.Counter()
            for r in sub:
                uniq = "unik" if r["n_win"] == "1" else "banyak"
                nl = "nonlokal" if categories(r)["D1orD2"] else "lokal"
                cells[(dtw_bin(int(r["dtw"])), uniq, nl)] += 1
            d["cells_D1orD2"] = {f"{a}|{b}|{c}": v for (a, b, c), v in sorted(cells.items())}
            # Jenis langkah pertama x kategori (D3: langkah biasa yang menyiapkan tangkapan non-lokal)
            d3 = collections.Counter()
            for r in sub:
                first = "biasa" if r["opt_capture"] == "0" else "tangkap"
                nl = "nonlokal" if categories(r)["D1orD2"] else "lokal"
                d3[f"{first}|{nl}"] += 1
            d["first_move_x_D1orD2_pct"] = {x: round(pct(d3[x], n), 2) for x in sorted(d3)}
            lg = collections.Counter()
            lcells = collections.Counter()
            for r in sub:
                g = ladder_groups(r)
                for x, ok in g.items():
                    lg[x] += ok
                if g["ladder"]:
                    lcells[(dtw_bin(int(r["dtw"])), "godaan" if g["ladder_godaan"] else "tanpa_godaan")] += 1
            d["ladder_count"] = dict(lg)
            d["ladder_pct"] = {x: round(pct(lg[x], n), 3) for x in lg}
            d["ladder_cells"] = {f"{a}|{b}": v for (a, b), v in sorted(lcells.items())}
        s[name] = d
    return s


def md_report(summary, args):
    L = ["# E10: distribusi kategori taktik penentu", "",
         f"Sampel per kelas: {args.samples:,} keadaan wakil acak (seed {args.seed}). "
         "Tangkapan penentu = tangkapan pertama pihak yang menang di jalur optimal.", ""]
    L += ["## Posisi MENANG (pihak yang jalan menang)", "",
          "| Kelas | n | jarak ≥3 | jarak ≥4 | loop ≥2 | jarak ≥3 atau loop ≥2 | tangkapan langsung (k=0) "
          "| langkah optimal biasa | langkah menang unik |",
          "|---|---|---|---|---|---|---|---|---|"]
    for cls, s in summary.items():
        w = s["win"]
        c = w["categories_pct"]
        L.append(f"| {cls} | {w['n']:,} | {c['D1_cheb>=3']:.1f}% | {c['D1_cheb>=4']:.1f}% | "
                 f"{c['D2_loops>=2']:.1f}% | {c['D1orD2']:.1f}% | {w['k']['0']:.1f}% | "
                 f"{w['opt_move_quiet_pct']:.1f}% | {w['unique_win_move_pct']:.1f}% |")
    L += ["", "## Kelompok ladder (MENANG)", "",
          "Ladder: semua langkah menang adalah langkah biasa dan tangkapan penentu non-lokal. "
          "Dengan godaan: ladder dan ada tangkapan legal (tidak ada yang menang). "
          "Definisi lama (E10-run01): langkah optimal pertama biasa dan tangkapan penentu non-lokal.", "",
          "| Kelas | ladder (lama) | ladder | dengan godaan | tanpa godaan |", "|---|---|---|---|---|"]
    for cls, s in summary.items():
        c, p = s["win"]["ladder_count"], s["win"]["ladder_pct"]
        L.append(f"| {cls} | {c['ladder_lama']:,} ({p['ladder_lama']:.2f}%) | {c['ladder']:,} "
                 f"({p['ladder']:.2f}%) | {c['ladder_godaan']:,} ({p['ladder_godaan']:.2f}%) | "
                 f"{c['ladder'] - c['ladder_godaan']:,} |")
    L += ["", "Per DTW (ladder): " + "; ".join(f"**{cls}** {s['win']['ladder_cells']}"
                                                for cls, s in summary.items())]
    L += ["", "## Posisi KALAH (lawan punya kemenangan paksa)", "",
          "| Kelas | n | jarak ≥3 | loop ≥2 | jarak ≥3 atau loop ≥2 |", "|---|---|---|---|---|"]
    for cls, s in summary.items():
        w = s["loss"]
        c = w["categories_pct"]
        L.append(f"| {cls} | {w['n']:,} | {c['D1_cheb>=3']:.1f}% | {c['D2_loops>=2']:.1f}% | "
                 f"{c['D1orD2']:.1f}% |")
    L += ["", "## Distribusi geometri (MENANG)", ""]
    for cls, s in summary.items():
        w = s["win"]
        L.append(f"- **{cls}** jarak: {w['cheb']} | loop: {w['loops']} | k: {w['k']}")
    L += ["", "## Langkah pertama × kategori (MENANG, % dari posisi menang)", ""]
    for cls, s in summary.items():
        L.append(f"- **{cls}**: {s['win']['first_move_x_D1orD2_pct']}")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E10-run02")
    ap.add_argument("--samples", type=int, default=500000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--classes", default="3v3,4v3,4v4,5v3,6v2")
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(os.path.join(out, "samples"), exist_ok=True)
    info = run_info(args.run_id, vars(args))
    log(out, f"E10 mulai: kelas {args.classes}, {args.samples:,} sampel per kelas")
    t0 = time.time()
    summary = {}
    for i, cls in enumerate(args.classes.split(","), 1):
        csv_path = os.path.join(out, "samples", f"{cls}.csv")
        log(out, f"[{i}/{len(args.classes.split(','))}] {cls}: muat DB dan analisis ...")
        res = subprocess.run([TOOL, "--db", DB, "--class", cls, "--samples", str(args.samples),
                              "--seed", str(args.seed + i), "--out", csv_path],
                             capture_output=True, text=True)
        for line in res.stdout.strip().splitlines():
            log(out, "    " + line)
        if res.returncode != 0:
            log(out, f"GAGAL {cls}: {res.stderr.strip()}")
            sys.exit(1)
        with open(csv_path) as f:
            rows = list(csv.DictReader(f))
        summary[cls] = summarise(rows)
        with open(csv_path, "rb") as src, gzip.open(csv_path + ".gz", "wb") as dst:
            shutil.copyfileobj(src, dst)
        os.remove(csv_path)
        w = summary[cls]["win"]
        log(out, f"    {cls}: menang {w['n']:,}, non-lokal (jarak≥3 atau loop≥2) "
                 f"{w['categories_pct']['D1orD2']:.1f}%, langkah menang unik "
                 f"{w['unique_win_move_pct']:.1f}%")
    write_json(os.path.join(out, "summary.json"), summary)
    with open(os.path.join(out, "summary.md"), "w") as f:
        f.write(md_report(summary, args))
    info["seconds"] = round(time.time() - t0, 1)
    write_json(os.path.join(out, "run.json"), info)
    log(out, f"E10 SELESAI dalam {time.time() - t0:.0f} s -> {out}/summary.md")


if __name__ == "__main__":
    main()
