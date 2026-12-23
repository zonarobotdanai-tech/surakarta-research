# E10: distribusi kategori taktik penentu

Sampel per kelas: 1,000,000 keadaan wakil acak (seed 2026). Tangkapan penentu = tangkapan pertama pihak yang menang di jalur optimal.

## Posisi MENANG (pihak yang jalan menang)

| Kelas | n | jarak ≥3 | jarak ≥4 | loop ≥2 | jarak ≥3 atau loop ≥2 | tangkapan langsung (k=0) | langkah optimal biasa | langkah menang unik |
|---|---|---|---|---|---|---|---|---|
| 3v3 | 698,681 | 43.5% | 16.0% | 25.3% | 50.5% | 95.8% | 4.2% | 20.4% |
| 4v3 | 577,292 | 44.1% | 16.5% | 23.8% | 50.0% | 93.5% | 6.5% | 8.3% |
| 4v4 | 697,781 | 37.0% | 12.5% | 18.8% | 41.9% | 96.0% | 4.0% | 14.5% |
| 5v3 | 513,501 | 41.9% | 15.6% | 20.5% | 46.5% | 91.6% | 8.4% | 1.5% |
| 6v2 | 500,018 | 41.8% | 15.3% | 19.6% | 46.1% | 90.5% | 9.5% | 0.0% |

## Kelompok ladder (MENANG)

Ladder: semua langkah menang adalah langkah biasa dan tangkapan penentu non-lokal. Dengan godaan: ladder dan ada tangkapan legal (tidak ada yang menang). Definisi lama (E10-run01): langkah optimal pertama biasa dan tangkapan penentu non-lokal.

| Kelas | ladder (lama) | ladder | dengan godaan | tanpa godaan |
|---|---|---|---|---|
| 3v3 | 14,493 (2.07%) | 9,143 (1.31%) | 4,528 (0.65%) | 4,615 |
| 4v3 | 17,128 (2.97%) | 5,262 (0.91%) | 1,851 (0.32%) | 3,411 |
| 4v4 | 10,052 (1.44%) | 4,205 (0.60%) | 2,522 (0.36%) | 1,683 |
| 5v3 | 18,359 (3.58%) | 3,513 (0.68%) | 497 (0.10%) | 3,016 |
| 6v2 | 20,872 (4.17%) | 6,989 (1.40%) | 84 (0.02%) | 6,905 |

Per DTW (ladder): **3v3** {'12-19|godaan': 2042, '12-19|tanpa_godaan': 952, '20-99|godaan': 36, '20-99|tanpa_godaan': 21, '6-11|godaan': 2450, '6-11|tanpa_godaan': 3642}; **4v3** {'12-19|godaan': 1141, '12-19|tanpa_godaan': 1161, '20-99|godaan': 30, '20-99|tanpa_godaan': 14, '6-11|godaan': 680, '6-11|tanpa_godaan': 2236}; **4v4** {'12-19|godaan': 2070, '12-19|tanpa_godaan': 1282, '20-99|godaan': 325, '20-99|tanpa_godaan': 129, '6-11|godaan': 127, '6-11|tanpa_godaan': 272}; **5v3** {'12-19|godaan': 323, '12-19|tanpa_godaan': 536, '20-99|godaan': 16, '20-99|tanpa_godaan': 11, '6-11|godaan': 158, '6-11|tanpa_godaan': 2469}; **6v2** {'2-5|godaan': 55, '2-5|tanpa_godaan': 3625, '6-11|godaan': 29, '6-11|tanpa_godaan': 3280}

## Posisi KALAH (lawan punya kemenangan paksa)

| Kelas | n | jarak ≥3 | loop ≥2 | jarak ≥3 atau loop ≥2 |
|---|---|---|---|---|
| 3v3 | 93,903 | 38.2% | 21.8% | 44.0% |
| 4v3 | 276,679 | 38.9% | 20.5% | 44.1% |
| 4v4 | 104,499 | 30.4% | 17.0% | 35.6% |
| 5v3 | 460,642 | 38.0% | 18.4% | 42.4% |
| 6v2 | 499,659 | 40.4% | 18.4% | 44.3% |

## Distribusi geometri (MENANG)

- **3v3** jarak: {'1': 28.86, '2': 27.6, '3': 27.5, '4': 14.26, '5': 1.78} | loop: {'1': 74.72, '2': 18.59, '3': 5.05, '4': 1.63} | k: {'0': 95.78, '1-2': 3.21, '3-6': 0.78, '7+': 0.23}
- **4v3** jarak: {'1': 29.41, '2': 26.5, '3': 27.58, '4': 14.71, '5': 1.79} | loop: {'1': 76.18, '2': 18.21, '3': 4.55, '4': 1.07} | k: {'0': 93.49, '1-2': 4.95, '3-6': 1.38, '7+': 0.18}
- **4v4** jarak: {'1': 32.42, '2': 30.6, '3': 24.47, '4': 11.35, '5': 1.17} | loop: {'1': 81.17, '2': 15.31, '3': 3.0, '4': 0.52} | k: {'0': 96.01, '1-2': 3.08, '3-6': 0.75, '7+': 0.15}
- **5v3** jarak: {'1': 31.14, '2': 26.97, '3': 26.26, '4': 14.06, '5': 1.57} | loop: {'1': 79.52, '2': 16.45, '3': 3.47, '4': 0.56} | k: {'0': 91.57, '1-2': 7.1, '3-6': 1.28, '7+': 0.05}
- **6v2** jarak: {'1': 31.35, '2': 26.83, '3': 26.54, '4': 13.74, '5': 1.55} | loop: {'1': 80.4, '2': 15.76, '3': 3.34, '4': 0.5} | k: {'0': 90.48, '1-2': 8.48, '3-6': 1.04, '7+': 0.0}

## Langkah pertama × kategori (MENANG, % dari posisi menang)

- **3v3**: {'biasa|lokal': 2.15, 'biasa|nonlokal': 2.07, 'tangkap|lokal': 47.39, 'tangkap|nonlokal': 48.39}
- **4v3**: {'biasa|lokal': 3.54, 'biasa|nonlokal': 2.97, 'tangkap|lokal': 46.52, 'tangkap|nonlokal': 46.98}
- **4v4**: {'biasa|lokal': 2.54, 'biasa|nonlokal': 1.44, 'tangkap|lokal': 55.57, 'tangkap|nonlokal': 40.45}
- **5v3**: {'biasa|lokal': 4.86, 'biasa|nonlokal': 3.58, 'tangkap|lokal': 48.69, 'tangkap|nonlokal': 42.88}
- **6v2**: {'biasa|lokal': 5.34, 'biasa|nonlokal': 4.17, 'tangkap|lokal': 48.55, 'tangkap|nonlokal': 41.94}
