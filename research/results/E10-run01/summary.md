# E10: distribusi kategori taktik penentu

Sampel per kelas: 500,000 keadaan wakil acak (seed 2026). Tangkapan penentu = tangkapan pertama pihak yang menang di jalur optimal.

## Posisi MENANG (pihak yang jalan menang)

| Kelas | n | jarak ≥3 | jarak ≥4 | loop ≥2 | jarak ≥3 atau loop ≥2 | tangkapan langsung (k=0) | langkah optimal biasa | langkah menang unik |
|---|---|---|---|---|---|---|---|---|
| 3v3 | 348,824 | 43.5% | 16.0% | 25.2% | 50.4% | 95.7% | 4.3% | 20.4% |
| 4v3 | 288,748 | 44.2% | 16.5% | 23.9% | 50.0% | 93.5% | 6.5% | 8.3% |
| 4v4 | 349,257 | 37.0% | 12.6% | 18.9% | 41.9% | 96.0% | 4.0% | 14.5% |
| 5v3 | 256,960 | 41.9% | 15.7% | 20.4% | 46.5% | 91.6% | 8.4% | 1.5% |
| 6v2 | 250,220 | 41.8% | 15.3% | 19.6% | 46.1% | 90.5% | 9.5% | 0.0% |

## Posisi KALAH (lawan punya kemenangan paksa)

| Kelas | n | jarak ≥3 | loop ≥2 | jarak ≥3 atau loop ≥2 |
|---|---|---|---|---|
| 3v3 | 46,873 | 38.4% | 21.7% | 44.1% |
| 4v3 | 138,344 | 38.8% | 20.6% | 44.1% |
| 4v4 | 52,350 | 30.7% | 17.3% | 36.0% |
| 5v3 | 230,061 | 38.0% | 18.4% | 42.4% |
| 6v2 | 249,618 | 40.4% | 18.4% | 44.4% |

## Distribusi geometri (MENANG)

- **3v3** jarak: {'1': 28.94, '2': 27.53, '3': 27.5, '4': 14.23, '5': 1.79} | loop: {'1': 74.76, '2': 18.58, '3': 5.04, '4': 1.62} | k: {'0': 95.74, '1-2': 3.23, '3-6': 0.8, '7+': 0.23}
- **4v3** jarak: {'1': 29.45, '2': 26.39, '3': 27.62, '4': 14.76, '5': 1.78} | loop: {'1': 76.08, '2': 18.28, '3': 4.57, '4': 1.07} | k: {'0': 93.45, '1-2': 4.97, '3-6': 1.4, '7+': 0.18}
- **4v4** jarak: {'1': 32.29, '2': 30.69, '3': 24.47, '4': 11.38, '5': 1.18} | loop: {'1': 81.1, '2': 15.36, '3': 3.01, '4': 0.53} | k: {'0': 96.02, '1-2': 3.07, '3-6': 0.76, '7+': 0.15}
- **5v3** jarak: {'1': 31.16, '2': 26.91, '3': 26.22, '4': 14.12, '5': 1.58} | loop: {'1': 79.59, '2': 16.36, '3': 3.49, '4': 0.56} | k: {'0': 91.56, '1-2': 7.1, '3-6': 1.29, '7+': 0.05}
- **6v2** jarak: {'1': 31.41, '2': 26.76, '3': 26.56, '4': 13.73, '5': 1.54} | loop: {'1': 80.38, '2': 15.74, '3': 3.37, '4': 0.51} | k: {'0': 90.49, '1-2': 8.48, '3-6': 1.03, '7+': 0.0}

## Langkah pertama × kategori (MENANG, % dari posisi menang)

- **3v3**: {'biasa|lokal': 2.17, 'biasa|nonlokal': 2.09, 'tangkap|lokal': 47.41, 'tangkap|nonlokal': 48.33}
- **4v3**: {'biasa|lokal': 3.54, 'biasa|nonlokal': 3.01, 'tangkap|lokal': 46.45, 'tangkap|nonlokal': 47.0}
- **4v4**: {'biasa|lokal': 2.53, 'biasa|nonlokal': 1.45, 'tangkap|lokal': 55.54, 'tangkap|nonlokal': 40.49}
- **5v3**: {'biasa|lokal': 4.88, 'biasa|nonlokal': 3.56, 'tangkap|lokal': 48.65, 'tangkap|nonlokal': 42.91}
- **6v2**: {'biasa|lokal': 5.33, 'biasa|nonlokal': 4.18, 'tangkap|lokal': 48.53, 'tangkap|nonlokal': 41.95}
