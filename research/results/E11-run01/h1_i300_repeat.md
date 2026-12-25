# Analisis awal H1 (posisi MENANG, 895900 posisi)

Sumber: `per_posisi_i300_repeat.csv.gz`. Strata: kelas × DTW (1-3, 4-7, 8-11, 12-19, 20+) × jumlah langkah menang (1, 2-3, 4+). Selisih terstrata memakai bobot Mantel-Haenszel; ± = 1 galat baku.

## Tingkat kasar

| Kelompok | n | Blunder pasti | Akurasi value |
|---|---|---|---|
| Lokal | 475268 | 2.95% | 86.1% |
| Non-lokal | 420632 | 4.71% | 86.0% |
| Ladder | 8695 | 8.49% | 86.1% |
| Ladder dengan godaan | 2802 | 21.48% | 70.3% |

## Selisih terstrata (dibanding lokal)

| Perbandingan | Selisih blunder pasti | Selisih akurasi value | n dipakai |
|---|---|---|---|
| Non-lokal − lokal | +1.56 ± 0.04 pp | +0.3 ± 0.1 pp | 895893 |
| Ladder − lokal | +3.09 ± 0.29 pp | +6.6 ± 0.3 pp | 404995 |
| Ladder dengan godaan − lokal | +9.35 ± 0.80 pp | +12.0 ± 0.9 pp | 329736 |

## Blunder pasti per jarak chebyshev (terstrata, dibanding jarak chebyshev = 1)

| Jarak Chebyshev | n | Tingkat kasar | Selisih terstrata |
|---|---|---|---|
| 1 | 274000 | 3.09% | (acuan) |
| 2 | 249642 | 3.56% | +0.34 ± 0.05 pp |
| 3 | 237239 | 4.16% | +0.83 ± 0.05 pp |
| 4 | 121108 | 4.85% | +1.66 ± 0.06 pp |
| 5 | 13911 | 5.21% | +2.06 ± 0.17 pp |

## Blunder pasti per jumlah loop (terstrata, dibanding jumlah loop = 1)

| Jumlah loop | n | Tingkat kasar | Selisih terstrata |
|---|---|---|---|
| 1 | 700903 | 3.16% | (acuan) |
| 2 | 151787 | 5.35% | +2.00 ± 0.06 pp |
| 3 | 35123 | 7.37% | +3.89 ± 0.13 pp |
| 4 | 8087 | 11.91% | +7.81 ± 0.31 pp |
