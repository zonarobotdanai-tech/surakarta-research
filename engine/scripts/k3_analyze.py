#!/usr/bin/env python3
"""K3 / E11: analisis awal H1 dari hasil per posisi k3_eval.py (posisi MENANG).

Membandingkan blunder pasti (blunder_L) dan akurasi value antara kelompok lokal dan non-lokal
(dan ladder) dengan dua cara:
  kasar      : tingkat per kelompok, tanpa kontrol
  terstrata  : di dalam strata (kelas, ember DTW, ember jumlah langkah menang); selisih per strata
               digabung dengan bobot Mantel-Haenszel n_a*n_b/(n_a+n_b)
Ditambah tingkat blunder per jarak Chebyshev (1..5) dan per jumlah loop (1..4), terstrata dengan
cara yang sama terhadap kategori terendah.

Pemakaian:
  python3 k3_analyze.py --per-position per_posisi_i300_repeat.csv.gz --testset DIR --out ringkas.md
"""
import argparse
import collections
import csv
import gzip
import math
import os


def dtw_bucket(d):
    return "1-3" if d <= 3 else "4-7" if d <= 7 else "8-11" if d <= 11 else "12-19" if d <= 19 else "20+"


def nwin_bucket(n):
    return "1" if n == 1 else "2-3" if n <= 3 else "4+"


def load(per_pos, testset):
    geo = {}
    for fn in sorted(os.listdir(testset)):
        if not fn.endswith(".csv.gz"):
            continue
        for r in csv.DictReader(gzip.open(os.path.join(testset, fn), "rt")):
            if r["value"] == "1":
                geo[(r["class"], r["board"], r["side"])] = (int(r["cheb"]), int(r["loops"]), int(r["k"]))
    rows = []
    for r in csv.DictReader(gzip.open(per_pos, "rt")):
        if r["value"] != "1":
            continue
        cheb, loops, k = geo[(r["class"], r["board"], r["side"])]
        rows.append({"class": r["class"], "dtw": int(r["dtw"]), "n_win": int(r["n_win"]),
                     "groups": set(r["groups"].split("+")), "cheb": cheb, "loops": loops, "k": k,
                     "bL": int(r["blunder_L"]), "vok": int(r["value_ok"])})
    return rows


def stratum(r):
    return (r["class"], dtw_bucket(r["dtw"]), nwin_bucket(r["n_win"]))


def mh_diff(rows, is_a, is_b, key):
    """Selisih rata-rata (a - b) terstrata, bobot Mantel-Haenszel; plus galat baku kasar."""
    st = collections.defaultdict(lambda: [0, 0, 0, 0])   # n_a, sum_a, n_b, sum_b
    for r in rows:
        s = st[stratum(r)]
        if is_a(r):
            s[0] += 1; s[1] += r[key]
        elif is_b(r):
            s[2] += 1; s[3] += r[key]
    num = den = var = 0.0
    used = 0
    for na, sa, nb, sb in st.values():
        if na == 0 or nb == 0:
            continue
        w = na * nb / (na + nb)
        pa, pb = sa / na, sb / nb
        num += w * (pa - pb); den += w
        var += w * w * (pa * (1 - pa) / na + pb * (1 - pb) / nb)
        used += na + nb
    if den == 0:
        return float("nan"), float("nan"), 0
    return num / den, math.sqrt(var) / den, used


def rate(rows, pred, key):
    sel = [r[key] for r in rows if pred(r)]
    return (sum(sel) / len(sel) if sel else float("nan")), len(sel)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-position", required=True)
    ap.add_argument("--testset", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = load(a.per_position, a.testset)
    L = lambda r: "local" in r["groups"]
    N = lambda r: "nonlocal" in r["groups"]
    LAD = lambda r: "ladder" in r["groups"]
    TEM = lambda r: "tempted" in r["groups"]
    out = [f"# Analisis awal H1 (posisi MENANG, {len(rows)} posisi)", "",
           f"Sumber: `{os.path.basename(a.per_position)}`. Strata: kelas × DTW (1-3, 4-7, 8-11, 12-19, 20+) × "
           "jumlah langkah menang (1, 2-3, 4+). Selisih terstrata memakai bobot Mantel-Haenszel; ± = 1 galat baku.", "",
           "## Tingkat kasar", "", "| Kelompok | n | Blunder pasti | Akurasi value |", "|---|---|---|---|"]
    for name, pr in [("Lokal", L), ("Non-lokal", N), ("Ladder", LAD), ("Ladder dengan godaan", TEM)]:
        b, n = rate(rows, pr, "bL"); v, _ = rate(rows, pr, "vok")
        out.append(f"| {name} | {n} | {100*b:.2f}% | {100*v:.1f}% |")
    out += ["", "## Selisih terstrata (dibanding lokal)", "",
            "| Perbandingan | Selisih blunder pasti | Selisih akurasi value | n dipakai |", "|---|---|---|---|"]
    for name, pr in [("Non-lokal − lokal", N), ("Ladder − lokal", LAD), ("Ladder dengan godaan − lokal", TEM)]:
        db, sb, used = mh_diff(rows, pr, L, "bL"); dv, sv, _ = mh_diff(rows, pr, L, "vok")
        out.append(f"| {name} | {100*db:+.2f} ± {100*sb:.2f} pp | {100*dv:+.1f} ± {100*sv:.1f} pp | {used} |")
    for var, vals, lab in [("cheb", range(1, 6), "Jarak Chebyshev"), ("loops", range(1, 5), "Jumlah loop")]:
        out += ["", f"## Blunder pasti per {lab.lower()} (terstrata, dibanding {lab.lower()} = 1)", "",
                f"| {lab} | n | Tingkat kasar | Selisih terstrata |", "|---|---|---|---|"]
        for v in vals:
            b, n = rate(rows, lambda r: r[var] == v, "bL")
            if n == 0:
                continue
            if v == 1:
                out.append(f"| {v} | {n} | {100*b:.2f}% | (acuan) |")
            else:
                d, s, _ = mh_diff(rows, lambda r: r[var] == v, lambda r: r[var] == 1, "bL")
                out.append(f"| {v} | {n} | {100*b:.2f}% | {100*d:+.2f} ± {100*s:.2f} pp |")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
