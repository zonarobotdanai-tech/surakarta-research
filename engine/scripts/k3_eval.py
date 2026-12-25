#!/usr/bin/env python3
"""K3 / E11: evaluasi network MiniZero terhadap database endgame (network mentah, tanpa MCTS).

Masukan : set uji dari surakarta_e10 --moves 1 (CSV atau CSV.gz; satu baris per posisi, kolom
          "moves" berisi setiap langkah legal "asal-tujuan:N", N = nilai DB anak dari sudut
          pihak yang jalan: W/D/L).
Model   : file TorchScript MiniZero (weight_iter_*.pt). Dijalankan di container rlglab/minizero.

Untuk setiap posisi MENANG/KALAH (posisi SERI dilewati: di aturan asli MiniZero nilai DB seri
belum tentu seri):
  v_mover   : value network dari sudut pihak yang jalan. Target value MiniZero Surakarta adalah
              hasil dari sudut Hitam (getReturn), jadi tandanya dibalik saat Putih jalan.
  value_ok  : tanda v_mover sama dengan nilai DB (MENANG > 0, KALAH < 0)
  top       : langkah legal dengan logit policy tertinggi
  blunder_L : (posisi MENANG) langkah teratas menuju posisi KALAH  -> blunder pasti
  blunder_D : (posisi MENANG) langkah teratas menuju posisi SERI   -> dilaporkan terpisah
  p_win     : (posisi MENANG) massa policy (dinormalisasi atas langkah legal) pada langkah menang

Kelompok (dari kolom E10, tangkapan penentu di jalur optimal):
  nonlocal = cheb >= 3 atau loops >= 2; local = selain itu
  ladder   = MENANG, semua langkah menang langkah biasa (n_win_capture = 0), dan nonlocal
  tempted  = ladder dan ada tangkapan legal (n_capture > 0)

Input network (sama dengan SurakartaEnv::getFeatures): 18 channel 6x6. Channel 2h/2h+1 = bidak
sendiri/lawan h langkah lalu (h = 0..7), channel 16/17 = giliran Hitam/Putih. Posisi DB tidak
punya riwayat; --history repeat mengisi 8 riwayat dengan posisi sekarang, --history empty
hanya mengisi posisi sekarang (seperti awal permainan).

Pemakaian (di container):
  python3 k3_eval.py --set a.csv.gz b.csv.gz --models e9_asli/model/weight_iter_60000.pt \
      --names i300 --out DIR [--history repeat] [--batch 4096]
"""
import argparse
import collections
import csv
import gzip
import json
import os

import numpy as np
import torch


def read_set(paths):
    rows = []
    for p in paths:
        f = gzip.open(p, "rt") if p.endswith(".gz") else open(p)
        for r in csv.DictReader(f):
            if r["value"] == "0":
                continue
            rows.append(r)
    return rows


def group_of(r):
    cheb, loops = int(r["cheb"]), int(r["loops"])
    nonlocal_ = cheb >= 3 or loops >= 2
    g = ["nonlocal" if nonlocal_ else "local"]
    if r["value"] == "1" and nonlocal_ and int(r["n_win_capture"]) == 0:
        g.append("ladder")
        if int(r["n_capture"]) > 0:
            g.append("tempted")
    return g


def features(rows, history):
    x = np.zeros((len(rows), 18, 36), dtype=np.float32)
    for i, r in enumerate(rows):
        b, side = r["board"], r["side"]
        own = np.array([c == side for c in b], dtype=np.float32)
        opp = np.array([c not in (side, ".") for c in b], dtype=np.float32)
        steps = 8 if history == "repeat" else 1
        for h in range(steps):
            x[i, 2 * h], x[i, 2 * h + 1] = own, opp
        x[i, 16 if side == "B" else 17] = 1.0
    return x.reshape(len(rows), 18, 6, 6)


def evaluate(model, rows, history, batch, device):
    out = []
    for s in range(0, len(rows), batch):
        part = rows[s:s + batch]
        x = torch.from_numpy(features(part, history)).to(device)
        with torch.no_grad():
            o = model(x)
        logit = o["policy_logit"].float().cpu().numpy()
        value = o["value"].float().cpu().numpy().reshape(-1)
        for r, lg, v in zip(part, logit, value):
            moves = []
            for m in r["moves"].split():
                ft, n = m.split(":")
                a, b = map(int, ft.split("-"))
                moves.append((a * 36 + b, n, ft))
            ids = np.array([m[0] for m in moves])
            l = lg[ids]
            p = np.exp(l - l.max()); p /= p.sum()
            top = int(np.argmax(l))
            v_mover = float(v) if r["side"] == "B" else -float(v)
            win = r["value"] == "1"
            res = {
                "class": r["class"], "board": r["board"], "side": r["side"], "value": r["value"],
                "dtw": int(r["dtw"]), "n_legal": len(moves), "n_win": int(r["n_win"]),
                "groups": "+".join(group_of(r)), "v_mover": round(v_mover, 4),
                "value_ok": int((v_mover > 0) == win),
                "top": moves[top][2], "top_n": moves[top][1],
                "blunder_L": int(win and moves[top][1] == "L"),
                "blunder_D": int(win and moves[top][1] == "D"),
                "p_win": round(float(p[[m[1] == "W" for m in moves]].sum()), 4) if win else "",
            }
            out.append(res)
    return out


def summarise(res):
    """Ringkasan per (kelas, nilai, kelompok)."""
    acc = collections.defaultdict(lambda: collections.Counter())
    for r in res:
        val = "WIN" if r["value"] == "1" else "LOSS"
        keys = [("ALL", val, "all")] + [(r["class"], val, "all")]
        for g in r["groups"].split("+"):
            keys += [("ALL", val, g), (r["class"], val, g)]
        for k in keys:
            c = acc[k]
            c["n"] += 1
            c["value_ok"] += r["value_ok"]
            c["abs_err"] += abs((1.0 if val == "WIN" else -1.0) - r["v_mover"])
            if val == "WIN":
                c["blunder_L"] += r["blunder_L"]
                c["blunder_D"] += r["blunder_D"]
                c["p_win"] += r["p_win"]
    out = []
    for (cls, val, g), c in sorted(acc.items()):
        n = c["n"]
        row = {"class": cls, "value": val, "group": g, "n": n,
               "value_acc": round(c["value_ok"] / n, 4), "value_abs_err": round(c["abs_err"] / n, 4)}
        if val == "WIN":
            row.update(blunder_L=round(c["blunder_L"] / n, 4), blunder_D=round(c["blunder_D"] / n, 4),
                       p_win=round(c["p_win"] / n, 4))
        out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", nargs="+", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--names", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--history", default="repeat", choices=["repeat", "empty"])
    ap.add_argument("--batch", type=int, default=4096)
    ap.add_argument("--per-position", default="", help="nama model yang hasil per posisinya disimpan (csv.gz)")
    a = ap.parse_args()
    names = a.names or [os.path.basename(m) for m in a.models]
    os.makedirs(a.out, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    rows = read_set(a.set)
    print(f"{len(rows)} posisi menang/kalah dimuat; history={a.history}; device={device}", flush=True)
    summary = {}
    for path, name in zip(a.models, names):
        model = torch.jit.load(path, map_location=device).eval()
        res = evaluate(model, rows, a.history, a.batch, device)
        summary[name] = summarise(res)
        allw = next(s for s in summary[name] if s["class"] == "ALL" and s["value"] == "WIN" and s["group"] == "all")
        print(f"{name}: value_acc(MENANG) {allw['value_acc']:.3f} | blunder_L {allw['blunder_L']:.4f} | "
              f"blunder_D {allw['blunder_D']:.4f} | p_win {allw['p_win']:.3f}", flush=True)
        if name in a.per_position.split(","):
            with gzip.open(os.path.join(a.out, f"per_posisi_{name}_{a.history}.csv.gz"), "wt") as f:
                w = csv.DictWriter(f, fieldnames=list(res[0].keys()))
                w.writeheader(); w.writerows(res)
    with open(os.path.join(a.out, f"ringkasan_{a.history}.json"), "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
