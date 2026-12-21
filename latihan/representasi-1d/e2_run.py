"""E2: database baseline <= 4 bidak (RESEARCH_BRIEF bagian 2, E2).

Pakai:  python e2_run.py [--run-id E2-run01] [--max-pieces 4] [--seed 2026]
                         [--samples 10000] [--db-dir db]
Output: research/results/<run-id>/
          run.json          config, commit, hardware, waktu, puncak memori, lulus?
          classes.csv       statistik per kelas
          longest.json      contoh posisi DTW terpanjang per kelas
          crosscheck.json   hasil cek silang dengan search maju
        <db-dir>/<b>v<w>.bin  file database (tidak di-commit; bisa dibangun ulang)

Tiga verifikasi E2 (semua harus 100%):
  1. uji konsistensi untuk SEMUA keadaan;
  2. cek silang dengan search maju (minimax + memo, tanpa database) pada
     sampel acak keadaan dengan DTW <= 10, ditambah sampel SERI;
  3. jumlah keadaan per kelas = 2 * C(36,b) * C(36-b,w).
"""

import argparse
import csv
import math
import os
import random
import time

from database import (DRAW, LOSS, NAMES, WIN, build_class, classes_up_to,
                      lookup, save_all, stats)
from indexing import class_size, state_from_index
from papan import apply_move, build_neighbors, count, to_string
from runinfo import peak_rss_mb, run_info, write_json
from tangkapan import all_moves, build_circuit, opponent

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NB = build_neighbors()
CIRCUITS = [build_circuit(1), build_circuit(2)]


class Search:
    """Minimax maju dengan memo, tidak memakai database.
    win(d)  = pemain giliran bisa memaksa menang dalam <= d ply
    loss(d) = lawan bisa memaksa menang dalam <= d ply apa pun langkahnya"""

    def __init__(self):
        self.mw, self.ml = {}, {}

    def win(self, pos, player, d):
        if d <= 0:
            return False
        key = (pos, player, d)
        if key not in self.mw:
            enemy, res = opponent(player), False
            for f, t in all_moves(pos, player, NB, CIRCUITS):
                child = apply_move(pos, f, t)
                if count(child, enemy) == 0 or self.loss(child, enemy, d - 1):
                    res = True
                    break
            self.mw[key] = res
        return self.mw[key]

    def loss(self, pos, player, d):
        if d <= 0:
            return False
        key = (pos, player, d)
        if key not in self.ml:
            enemy = opponent(player)
            moves = all_moves(pos, player, NB, CIRCUITS)
            res = bool(moves)
            for f, t in moves:
                child = apply_move(pos, f, t)
                if count(child, enemy) == 0 or not self.win(child, enemy, d - 1):
                    res = False
                    break
            self.ml[key] = res
        return self.ml[key]


def consistent(dbs, pos, player):
    """Uji konsistensi satu keadaan (sama dengan test_level8_konsistensi)."""
    v, d = lookup(dbs, pos, player)
    enemy = opponent(player)
    kids = [lookup(dbs, apply_move(pos, f, t), enemy)
            for f, t in all_moves(pos, player, NB, CIRCUITS)]
    if v == WIN:
        losses = [dd for vv, dd in kids if vv == LOSS]
        return bool(losses) and min(losses) == d - 1
    if v == LOSS:
        return bool(kids) and all(vv == WIN for vv, _ in kids) \
            and max(dd for _, dd in kids) == d - 1
    return d == 0 and all(vv != LOSS for vv, _ in kids) \
        and (not kids or any(vv == DRAW for vv, _ in kids))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E2-run01")
    ap.add_argument("--max-pieces", type=int, default=4)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--samples", type=int, default=10000)
    ap.add_argument("--draw-samples", type=int, default=1000)
    ap.add_argument("--max-dtw", type=int, default=10)
    ap.add_argument("--db-dir", default="db")
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    config = vars(args).copy()
    info = run_info(args.run_id, config)
    t_all = time.time()

    # --- Bangun kelas satu per satu: waktu dan puncak memori per kelas ---
    dbs, rows, longest = {}, [], []
    for b, w in classes_up_to(args.max_pieces):
        t0 = time.time()
        dbs[(b, w)] = build_class(b, w, dbs, NB, CIRCUITS)
        secs = time.time() - t0
        values, dists = dbs[(b, w)]
        st = stats(values, dists)
        n = st["states"]
        expected_n = 2 * math.comb(36, b) * math.comb(36 - b, w)
        rows.append({
            "class": f"{b}v{w}", "black": b, "white": w, "states": n,
            "states_formula_ok": n == expected_n == 2 * class_size(b, w),
            "win": st["win"], "draw": st["draw"], "loss": st["loss"],
            "win_pct": round(100 * st["win"] / n, 2),
            "draw_pct": round(100 * st["draw"] / n, 2),
            "loss_pct": round(100 * st["loss"] / n, 2),
            "longest_win_ply": st["longest_win"], "longest_loss_ply": st["longest_loss"],
            "build_seconds": round(secs, 2), "peak_rss_mb_after": round(peak_rss_mb(), 1),
        })
        # contoh posisi MENANG terjauh (keadaan pertama dengan jarak terbesar)
        s = next(i for i in range(n)
                 if values[i] == WIN and dists[i] == st["longest_win"])
        pos, player = state_from_index(s, b, w)
        longest.append({"class": f"{b}v{w}", "state": s,
                        "to_move": "BLACK" if player == 1 else "WHITE",
                        "value": NAMES[WIN], "dtw_ply": st["longest_win"],
                        "board": to_string(pos).split("\n")})
        print(f"{b}v{w}: {n:>9,} keadaan, {secs:6.1f} s, "
              f"puncak memori {peak_rss_mb():7.1f} MB", flush=True)
    build_seconds = time.time() - t_all
    save_all(dbs, args.db_dir)

    # --- Verifikasi 1: konsistensi untuk SEMUA keadaan ---
    t0 = time.time()
    bad = []
    for b, w in dbs:
        for s in range(2 * class_size(b, w)):
            pos, player = state_from_index(s, b, w)
            if not consistent(dbs, pos, player):
                bad.append({"class": f"{b}v{w}", "state": s})
    consistency = {"checked": sum(r["states"] for r in rows),
                   "failures": len(bad), "examples": bad[:20],
                   "seconds": round(time.time() - t0, 1)}
    print("konsistensi:", consistency["failures"], "gagal dari", consistency["checked"], flush=True)

    # --- Verifikasi 2: cek silang dengan search maju ---
    rng = random.Random(args.seed)
    t0 = time.time()
    pools = {"decided": [], "draw": []}
    for (b, w), (values, dists) in dbs.items():
        for s in range(len(values)):
            if values[s] == DRAW:
                pools["draw"].append((b, w, s))
            elif dists[s] <= args.max_dtw:
                pools["decided"].append((b, w, s))
    sample = rng.sample(pools["decided"], min(args.samples, len(pools["decided"])))
    draws = rng.sample(pools["draw"], min(args.draw_samples, len(pools["draw"])))
    search, mism = Search(), []
    for b, w, s in sample:
        pos, player = state_from_index(s, b, w)
        v, d = lookup(dbs, pos, player)
        if v == WIN:
            ok = search.win(pos, player, d) and not search.win(pos, player, d - 1)
        else:
            ok = search.loss(pos, player, d) and not search.loss(pos, player, d - 1)
        if not ok:
            mism.append({"class": f"{b}v{w}", "state": s, "value": NAMES[v], "dist": d})
    draw_mism = []
    for b, w, s in draws:
        pos, player = state_from_index(s, b, w)
        if search.win(pos, player, args.max_dtw) or search.loss(pos, player, args.max_dtw):
            draw_mism.append({"class": f"{b}v{w}", "state": s})
    crosscheck = {
        "seed": args.seed, "max_dtw": args.max_dtw,
        "decided_sampled": len(sample), "decided_mismatches": len(mism),
        "draws_sampled": len(draws), "draw_mismatches": len(draw_mism),
        "draw_check_note": f"SERI diperiksa: tidak ada menang/kalah paksa dalam "
                           f"<= {args.max_dtw} ply (batas atas, bukan bukti penuh)",
        "examples": (mism + draw_mism)[:20],
        "by_class": {c: sum(1 for x in sample if f"{x[0]}v{x[1]}" == c)
                     for c in [r["class"] for r in rows]},
        "seconds": round(time.time() - t0, 1),
    }
    print("cek silang:", crosscheck["decided_mismatches"], "beda dari",
          crosscheck["decided_sampled"], "|", crosscheck["draw_mismatches"],
          "beda dari", crosscheck["draws_sampled"], "SERI", flush=True)

    # --- Simpan output mentah ---
    with open(os.path.join(out, "classes.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    write_json(os.path.join(out, "longest.json"), longest)
    write_json(os.path.join(out, "crosscheck.json"), crosscheck)
    passed = (consistency["failures"] == 0 and crosscheck["decided_mismatches"] == 0
              and crosscheck["draw_mismatches"] == 0
              and all(r["states_formula_ok"] for r in rows))
    info.update({
        "passed": passed,
        "build_seconds": round(build_seconds, 1),
        "total_seconds": round(time.time() - t_all, 1),
        "peak_rss_mb": round(peak_rss_mb(), 1),
        "consistency": {k: consistency[k] for k in ("checked", "failures", "seconds")},
        "db_files": os.path.abspath(args.db_dir),
    })
    write_json(os.path.join(out, "run.json"), info)
    print("E2", "LULUS" if passed else "GAGAL", "->", out, flush=True)


if __name__ == "__main__":
    main()
