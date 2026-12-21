"""E4: simetri papan (RESEARCH_BRIEF bagian 2, E4).

Pakai:  python e4_run.py [--run-id E4-run01] [--db-dir db] [--max-pieces 4]
Butuh database dari E2 di --db-dir (python e2_run.py).
Output: research/results/<run-id>/
          run.json            config, commit, hardware, waktu, puncak memori, lulus?
          symmetries.csv      per transformasi: lintasan, langkah, nilai database
          orbits.csv          per kelas: keadaan vs kelompok simetri (dihitung langsung)
          projection.csv      perkiraan ukuran sampai 6 bidak (lemma Burnside)

Tiga pemeriksaan per transformasi:
  1. Lintasan: setiap lintasan dipetakan ke lintasan yang SAMA jenisnya,
     sebagai urutan melingkar (boleh bergeser / terbalik arah), dan setiap
     sambungan loop dipetakan ke sambungan loop.
  2. Langkah: untuk setiap keadaan <= 3 bidak, langkah sah dari posisi hasil
     transformasi = hasil transformasi langkah sah posisi asli.
  3. Database: untuk SETIAP keadaan <= max-pieces bidak, nilai dan jarak
     posisi hasil transformasi sama dengan nilai posisi asli.
Sebuah simetri hanya boleh dipakai untuk menghemat memori jika ketiganya lulus.
"""

import argparse
import csv
import math
import os
import time

from database import classes_up_to, load_all
from indexing import class_size, state_from_index, state_index
from papan import N, SIZE, build_neighbors, to_coord, to_index
from runinfo import peak_rss_mb, run_info, write_json
from tangkapan import LOOP_AFTER, all_moves, build_circuit

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
L = SIZE - 1   # 5

# 8 simetri persegi, sebagai fungsi (baris, kolom) -> (baris, kolom)
TRANSFORMS = {
    "identitas":          lambda r, c: (r, c),
    "putar 90":           lambda r, c: (c, L - r),
    "putar 180":          lambda r, c: (L - r, L - c),
    "putar 270":          lambda r, c: (L - c, r),
    "cermin kiri-kanan":  lambda r, c: (r, L - c),
    "cermin atas-bawah":  lambda r, c: (L - r, c),
    "cermin diagonal":    lambda r, c: (c, r),
    "cermin antidiagonal": lambda r, c: (L - c, L - r),
}


def permutation(f):
    """Transformasi sebagai tabel petak: perm[i] = petak tujuan petak i."""
    return [to_index(*f(*to_coord(i))) for i in range(N)]


def apply_perm(pos, perm):
    """Posisi baru: isi petak i pindah ke petak perm[i]."""
    out = [0] * N
    for i in range(N):
        out[perm[i]] = pos[i]
    return tuple(out)


def circuit_ok(perm, circuits):
    """Cek 1. Lintasan k dipetakan ke lintasan k sebagai urutan melingkar,
    dan sambungan loop tetap sambungan loop."""
    for circuit in circuits:
        mapped = [perm[x] for x in circuit]
        n = len(circuit)
        found = False
        for direction in (1, -1):
            for offset in range(n):
                # mapped[i] harus sama dengan circuit[offset + direction * i]
                if all(mapped[i] == circuit[(offset + direction * i) % n] for i in range(n)):
                    # sambungan i -> i+1 di lintasan asli = sambungan
                    # j -> j+direction di lintasan tujuan, dengan j = offset + direction*i
                    loops_ok = True
                    for i in range(n):
                        j = (offset + direction * i) % n
                        target_edge = j if direction == 1 else (j - 1) % n
                        if (i in LOOP_AFTER) != (target_edge in LOOP_AFTER):
                            loops_ok = False
                            break
                    if loops_ok:
                        found = True
                        break
            if found:
                break
        if not found:
            return False
    return True


def fixed_placements(perm, b, w):
    """Banyaknya penempatan (b Hitam, w Putih) yang tidak berubah oleh perm:
    setiap siklus perm harus seluruhnya kosong, Hitam, atau Putih.
    Dihitung dengan DP atas panjang siklus (untuk lemma Burnside)."""
    seen, cycles = [False] * N, []
    for i in range(N):
        if not seen[i]:
            length, j = 0, i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                length += 1
            cycles.append(length)
    ways = {(0, 0): 1}                       # (bidak Hitam terpakai, Putih terpakai) -> cara
    for length in cycles:
        new = {}
        for (x, y), n in ways.items():
            for dx, dy in ((0, 0), (length, 0), (0, length)):   # kosong / Hitam / Putih
                if x + dx <= b and y + dy <= w:
                    new[(x + dx, y + dy)] = new.get((x + dx, y + dy), 0) + n
        ways = new
    return ways.get((b, w), 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="E4-run01")
    ap.add_argument("--db-dir", default="db")
    ap.add_argument("--max-pieces", type=int, default=4)
    ap.add_argument("--move-check-pieces", type=int, default=3)
    ap.add_argument("--projection-pieces", type=int, default=6)
    args = ap.parse_args()

    out = os.path.join(REPO, "research", "results", args.run_id)
    os.makedirs(out, exist_ok=True)
    info = run_info(args.run_id, vars(args).copy())
    t_all = time.time()

    nb = build_neighbors()
    circuits = [build_circuit(1), build_circuit(2)]
    perms = {name: permutation(f) for name, f in TRANSFORMS.items()}
    dbs = load_all(args.db_dir, args.max_pieces)
    print(f"database dimuat: {sum(len(v) for v, _ in dbs.values()):,} keadaan", flush=True)

    rows = []
    for k, (name, perm) in enumerate(perms.items(), start=1):
        print(f"[{k}/8] {name}: cek lintasan, langkah, database ...", flush=True)
        t0 = time.time()
        # 1. lintasan dan loop
        c_ok = circuit_ok(perm, circuits)
        # tetangga juga harus tetap tetangga (langkah biasa)
        nb_ok = all(sorted(perm[j] for j in nb[i]) == nb[perm[i]] for i in range(N))

        # 2. generator langkah, semua keadaan <= move-check-pieces bidak
        move_checked = move_bad = 0
        for b, w in classes_up_to(args.move_check_pieces):
            for s in range(2 * class_size(b, w)):
                pos, player = state_from_index(s, b, w)
                tpos = apply_perm(pos, perm)
                want = sorted((perm[f], perm[t]) for f, t in all_moves(pos, player, nb, circuits))
                got = sorted(all_moves(tpos, player, nb, circuits))
                move_checked += 1
                move_bad += want != got

        # 3. nilai database, SEMUA keadaan <= max-pieces bidak
        db_checked = db_bad = 0
        examples = []
        total_db = sum(len(v) for v, _ in dbs.values())
        for (b, w), (values, dists) in dbs.items():
            for s in range(len(values)):
                if db_checked % 250_000 == 0:
                    print(f"  [{name}] database {db_checked:>9,}/{total_db:,} "
                          f"({100 * db_checked / total_db:4.1f}%), beda sejauh ini {db_bad}",
                          flush=True)
                pos, player = state_from_index(s, b, w)
                t = state_index(apply_perm(pos, perm), player)
                db_checked += 1
                if values[s] != values[t] or dists[s] != dists[t]:
                    db_bad += 1
                    if len(examples) < 5:
                        examples.append(f"{b}v{w}:{s}")
        ok = c_ok and nb_ok and move_bad == 0 and db_bad == 0
        rows.append({"transform": name, "circuits_ok": c_ok, "neighbors_ok": nb_ok,
                     "move_states_checked": move_checked, "move_mismatches": move_bad,
                     "db_states_checked": db_checked, "db_mismatches": db_bad,
                     "passed": ok, "examples": " ".join(examples),
                     "seconds": round(time.time() - t0, 1)})
        print(f"{name:20} lintasan {'OK' if c_ok else 'BEDA'} | tetangga "
              f"{'OK' if nb_ok else 'BEDA'} | langkah beda {move_bad}/{move_checked} | "
              f"database beda {db_bad}/{db_checked} | {'LULUS' if ok else 'GAGAL'} "
              f"({time.time() - t0:.0f} s)", flush=True)

    valid = [r["transform"] for r in rows if r["passed"]]

    # --- Kelompok simetri (orbit) per kelas, dihitung langsung + Burnside ---
    group = [perms[n] for n in valid]
    print(f"menghitung kelompok simetri dengan {len(group)} simetri yang berlaku ...", flush=True)
    orbit_rows = []
    for b, w in classes_up_to(args.max_pieces):
        n_states = 2 * class_size(b, w)
        reps = 0
        for s in range(n_states):
            pos, player = state_from_index(s, b, w)
            if s == min(state_index(apply_perm(pos, p), player) for p in group):
                reps += 1           # s adalah wakil (indeks terkecil) kelompoknya
        burnside = 2 * sum(fixed_placements(p, b, w) for p in group) // len(group)
        orbit_rows.append({"class": f"{b}v{w}", "states": n_states, "orbits": reps,
                           "orbits_burnside": burnside, "match": reps == burnside,
                           "reduction": round(n_states / reps, 2)})
        print(f"{b}v{w}: {n_states:>9,} keadaan -> {reps:>9,} wakil "
              f"(Burnside {burnside:,}), {n_states / reps:.2f}x", flush=True)

    # --- Perkiraan sampai projection-pieces bidak (Burnside saja) ---
    proj_rows, tot_states, tot_orbits = [], 0, 0
    for b, w in classes_up_to(args.projection_pieces):
        n_states = 2 * math.comb(N, b) * math.comb(N - b, w)
        orbits = 2 * sum(fixed_placements(p, b, w) for p in group) // len(group)
        tot_states += n_states
        tot_orbits += orbits
        proj_rows.append({"class": f"{b}v{w}", "pieces": b + w, "states": n_states,
                          "orbits": orbits, "cumulative_states": tot_states,
                          "cumulative_orbits": tot_orbits})
    print(f"sampai {args.projection_pieces} bidak: {tot_states:,} keadaan -> "
          f"{tot_orbits:,} wakil ({tot_states / tot_orbits:.2f}x)", flush=True)

    for fname, data in (("symmetries.csv", rows), ("orbits.csv", orbit_rows),
                        ("projection.csv", proj_rows)):
        with open(os.path.join(out, fname), "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(data[0]))
            wr.writeheader()
            wr.writerows(data)

    passed = all(r["match"] for r in orbit_rows)   # E4 "lulus" = pemeriksaan selesai benar;
                                                   # simetri yang gagal tetap temuan
    info.update({"passed": passed, "valid_symmetries": valid,
                 "invalid_symmetries": [r["transform"] for r in rows if not r["passed"]],
                 "total_seconds": round(time.time() - t_all, 1),
                 "peak_rss_mb": round(peak_rss_mb(), 1)})
    write_json(os.path.join(out, "run.json"), info)
    print(f"simetri berlaku: {len(valid)}/8 -> {out}", flush=True)


if __name__ == "__main__":
    main()
