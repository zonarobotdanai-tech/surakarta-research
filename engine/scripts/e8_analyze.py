#!/usr/bin/env python3
"""E8 analisis 1: cara permainan self-play berakhir per iterasi (aturan K1).

Memutar ulang SGF MiniZero dengan engine/tools/e8_games.cpp (dikompilasi bersama sumber MiniZero)
dan meringkas alasan akhir permainan, hasil, panjang, dan jumlah tangkapan.
"""
import argparse, csv, io, json, os, subprocess, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHIM = os.path.join(REPO, "engine", "third_party_shim")


def compile_tool(mz, exe):
    src = os.path.join(mz, "minizero")
    inc = [SHIM, f"{src}/environment/surakarta", f"{src}/environment/base", f"{src}/environment",
           f"{src}/config", f"{src}/utils"]
    files = [os.path.join(REPO, "engine", "tools", "e8_games.cpp"),
             f"{src}/environment/surakarta/surakarta.cpp", f"{src}/environment/base/base_env.cpp",
             f"{src}/config/configuration.cpp", f"{src}/config/configure_loader.cpp",
             f"{src}/utils/random.cpp", f"{src}/utils/sgf_loader.cpp"]
    subprocess.run(["g++", "-std=c++20", "-O2", "-DSURAKARTA"] + [f"-I{i}" for i in inc] + files
                   + ["-o", exe], check=True)


RULE_ARGS = {"k1": ["1", "1"], "asli": ["0", "1"], "ulangdilarang": ["1", "0"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minizero", default=os.path.join(REPO, "..", "minizero"))
    ap.add_argument("--train-dir", default="e8_pilot")
    ap.add_argument("--iters", default="1,10,20,40,60,80")
    ap.add_argument("--rules", default="k1", choices=["k1", "asli", "ulangdilarang"],
                    help="aturan yang dipakai saat game dimainkan (menentukan cara replay)")
    ap.add_argument("--out", default=os.path.join(REPO, "research", "results", "E8-run01", "analisis"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    exe = os.path.join(a.out, "e8_games")
    compile_tool(a.minizero, exe)
    summary = {}
    for it in [int(x) for x in a.iters.split(",")]:
        sgf = os.path.join(a.minizero, a.train_dir, "sgf", f"{it}.sgf")
        out = subprocess.run([exe] + RULE_ARGS[a.rules], stdin=open(sgf), capture_output=True, text=True, check=True).stdout
        rows = list(csv.DictReader(io.StringIO(out)))
        n = len(rows)
        reason = collections.Counter(r["reason"] for r in rows)
        draw = [r for r in rows if float(r["re"]) == 0]
        s = {
            "games": n,
            "reason_pct": {k: round(100 * v / n, 1) for k, v in reason.most_common()},
            "draw_pct": round(100 * len(draw) / n, 1),
            "avg_len": round(sum(int(r["len"]) for r in rows) / n, 1),
            "pct_positions_le8": round(100 * sum(int(r["plies_le8"]) for r in rows) / max(1, sum(int(r["len"]) for r in rows)), 2),
            "pct_games_reach_le8": round(100 * sum(1 for r in rows if int(r["plies_le8"]) > 0) / n, 1),
            "avg_captures": round(sum(int(r["captures"]) for r in rows) / n, 2),
            "avg_pieces_left_draw": round(sum(int(r["nB"]) + int(r["nW"]) for r in draw) / max(1, len(draw)), 2),
            "draw_pieces_hist": dict(sorted(collections.Counter(int(r["nB"]) + int(r["nW"]) for r in draw).items())),
        }
        summary[it] = s
        print(it, json.dumps(s, ensure_ascii=False))
    json.dump(summary, open(os.path.join(a.out, "akhir_permainan.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
