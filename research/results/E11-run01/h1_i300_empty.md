# Analisis awal H1 (posisi MENANG, 895900 posisi)

Sumber: `per_posisi_i300_empty.csv.gz`. Strata: kelas × DTW (1-3, 4-7, 8-11, 12-19, 20+) × jumlah langkah menang (1, 2-3, 4+). Selisih terstrata memakai bobot Mantel-Haenszel; ± = 1 galat baku.

## Tingkat kasar

| Kelompok | n | Blunder pasti | Akurasi value |
|---|---|---|---|
| Lokal | 475268 | 2.92% | 75.6% |
| Non-lokal | 420632 | 4.39% | 75.8% |
| Ladder | 8695 | 11.83% | 67.8% |
| Ladder dengan godaan | 2802 | 29.12% | 43.9% |

## Selisih terstrata (dibanding lokal)

| Perbandingan | Selisih blunder pasti | Selisih akurasi value | n dipakai |
|---|---|---|---|
| Non-lokal − lokal | +1.22 ± 0.04 pp | +0.5 ± 0.1 pp | 895893 |
| Ladder − lokal | +5.13 ± 0.33 pp | +2.1 ± 0.4 pp | 404995 |
| Ladder dengan godaan − lokal | +14.31 ± 0.89 pp | +6.8 ± 0.9 pp | 329736 |

## Blunder pasti per jarak chebyshev (terstrata, dibanding jarak chebyshev = 1)

| Jarak Chebyshev | n | Tingkat kasar | Selisih terstrata |
|---|---|---|---|
| 1 | 274000 | 2.39% | (acuan) |
| 2 | 249642 | 3.86% | +1.38 ± 0.05 pp |
| 3 | 237239 | 4.41% | +1.74 ± 0.05 pp |
| 4 | 121108 | 4.28% | +1.76 ± 0.06 pp |
| 5 | 13911 | 3.87% | +1.39 ± 0.15 pp |

## Blunder pasti per jumlah loop (terstrata, dibanding jumlah loop = 1)

| Jumlah loop | n | Tingkat kasar | Selisih terstrata |
|---|---|---|---|
| 1 | 700903 | 3.29% | (acuan) |
| 2 | 151787 | 4.32% | +0.80 ± 0.05 pp |
| 3 | 35123 | 5.57% | +1.86 ± 0.11 pp |
| 4 | 8087 | 9.90% | +5.62 ± 0.28 pp |
