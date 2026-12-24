#!/usr/bin/env python3
"""E8 analisis 2: adu dua checkpoint MiniZero Surakarta lewat GTP (dijalankan di dalam container).

gogui-twogtp tidak bisa dipakai: ia memeriksa langkah dengan aturan Go. Skrip ini menjalankan dua
proses minizero_surakarta (konsol GTP), bergantian genmove/play, sampai salah satu menjawab PASS
(permainan selesai menurut env MiniZero) atau Resign. Hasil dari final_score (+1 = Hitam menang).
Warna bergantian: game genap -> model A Hitam.

Pemakaian: e8_match.py --a MODEL_A --b MODEL_B --games N --out FILE.csv [--parallel P] [--conf CFG]
Progres: satu baris per game ke FILE.csv (game,a_color,result_a,reason,plies).
"""
import argparse, subprocess, multiprocessing as mp, os, sys

EXE = "build/surakarta/minizero_surakarta"


class Engine:
    def __init__(self, conf, model, seed):
        # Seed unik per engine: tanpa ini semua proses memakai program_seed=0 dari cfg,
        # sehingga setiap game dengan warna yang sama identik (ditemukan 24 Des 2026).
        self.p = subprocess.Popen([EXE, "-mode", "console", "-conf_file", conf,
                                   "-conf_str", f"nn_file_name={model}:program_auto_seed=false:program_seed={seed}"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)

    def cmd(self, c):
        self.p.stdin.write(c + "\n"); self.p.stdin.flush()
        out = []
        while True:
            line = self.p.stdout.readline()
            if line == "":
                raise RuntimeError(f"engine mati saat '{c}'")
            if line.strip() == "" and out:
                break
            if line.strip():
                out.append(line.strip())
        r = out[0]
        if not r.startswith("="):
            raise RuntimeError(f"'{c}' -> {r}")
        return r[1:].strip()

    def close(self):
        try:
            self.p.stdin.write("quit\n"); self.p.stdin.flush(); self.p.wait(timeout=10)
        except Exception:
            self.p.kill()


def play_game(args):
    g, a, b, conf, max_plies = args
    a_black = g % 2 == 0
    sa, sb = 1000 + 2 * g, 1001 + 2 * g
    black, white = (Engine(conf, a, sa), Engine(conf, b, sb)) if a_black else (Engine(conf, b, sb), Engine(conf, a, sa))
    try:
        for e in (black, white):
            e.cmd("clear_board")
        eng = {"b": black, "w": white}
        color, plies, reason, score = "b", 0, "", 0.0
        while True:
            mv = eng[color].cmd(f"genmove {color}")
            if mv.upper() == "PASS":
                score = float(eng[color].cmd("final_score")); reason = "selesai"; break
            if mv.lower() == "resign":
                score = -1.0 if color == "b" else 1.0; reason = "menyerah"; break
            other = "w" if color == "b" else "b"
            eng[other].cmd(f"play {color} {mv}")
            plies += 1
            if plies >= max_plies:
                score = 0.0; reason = "batas_ply"; break
            color = other
        result_a = score if a_black else -score
        return g, ("B" if a_black else "W"), result_a, reason, plies
    finally:
        black.close(); white.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--games", type=int, default=100); ap.add_argument("--parallel", type=int, default=6)
    ap.add_argument("--conf", default="e8_pilot/e8_pilot.cfg"); ap.add_argument("--max-plies", type=int, default=2000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.out, "w") as f:
        f.write("game,a_color,result_a,reason,plies\n")
    jobs = [(g, a.a, a.b, a.conf, a.max_plies) for g in range(a.games)]
    with mp.Pool(a.parallel) as pool:
        for r in pool.imap_unordered(play_game, jobs):
            with open(a.out, "a") as f:
                f.write(",".join(str(x) for x in r) + "\n")


if __name__ == "__main__":
    main()
