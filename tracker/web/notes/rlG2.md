# Taktik lokal dan non-lokal (definisi H1)

## 1. Apa itu
**Taktik** = langkah atau rangkaian langkah yang menentukan hasil. Di Surakarta hampir selalu berujung pada **tangkapan**.

- **Lokal:** semua yang penting terjadi **di area kecil**. Penangkap dan target berdekatan, lintasannya pendek (1 loop).
- **Non-lokal:** untuk melihat tangkapannya, harus **menghubungkan petak-petak yang berjauhan**. Penangkap di satu sisi papan, target di sisi lain, bidak berjalan jauh melewati beberapa loop, dan **semua petak di jalurnya harus kosong**.

**Analogi Go:** *ladder*. Batu yang dikejar lari diagonal melintasi papan, dan hasilnya ditentukan satu batu di ujung lain papan. Manusia mudah melihatnya, network AlphaZero sering salah.

## 2. Dasar klasifikasi

### a. Teori: cara kerja neural network
- CNN membangun pemahaman dari **pola kecil** (filter 3×3) yang digabung lapis demi lapis. Pola dari **banyak petak berjauhan yang harus terpenuhi sekaligus** lebih sulit dirakit.
- Paper ResTNet (Ju, Wu, Shih & Wu, IJCAI 2025, lab Prof. Ti-Rong Wu) menunjukkan masalah ini di Go dengan ladder, dan mengusulkan *attention* global.
- **H1:** tangkapan lewat lintasan panjang adalah "ladder"-nya Surakarta.

### b. Geometri Surakarta

| Ukuran | Kenapa relevan |
|---|---|
| **Jarak papan** penangkap–target (Chebyshev, 1–5) | Makin jauh, makin besar area yang harus dilihat sekaligus |
| **Jumlah loop** (1–4) | Tiap loop membuat jalur **berbelok** ke sisi lain papan |
| **Panjang lintasan** (petak) | Tiap petak di jalur harus kosong: makin panjang, makin banyak syarat bersamaan |

### c. Database: tangkapan mana yang diukur
**Tangkapan penentu** = tangkapan pertama pihak yang menang ketika **kedua pihak bermain sempurna** menurut database (pemenang memilih kemenangan tercepat, yang kalah bertahan selama mungkin). Jadi yang dinilai adalah taktik yang **benar-benar menentukan hasil**.

## 3. Ambang: jarak ≥ 3 atau ≥ 2 loop
- **Jarak ≥ 3:** jarak maksimum 5, jadi ≥ 3 = melintasi lebih dari separuh papan.
- **≥ 2 loop:** berbelok di dua sudut, melintasi minimal dua sisi papan.
- **E10-run01:** dengan ambang ini, 42–50% posisi menang non-lokal, jadi kedua kelompok seimbang.

| Kelas | Non-lokal | Tangkapan langsung | Langkah optimal biasa | Langkah menang unik |
|---|---|---|---|---|
| 3v3 | 50,4% | 95,7% | 4,3% | 20,4% |
| 4v4 | 41,9% | 96,0% | 4,0% | 14,5% |
| 5v3 | 46,5% | 91,6% | 8,4% | 1,5% |

Kelompok ketiga (paling mirip ladder): **langkah optimal berupa langkah biasa** yang menyiapkan tangkapan non-lokal.

**Catatan jujur:** ambang adalah **pilihan peneliti**. Karena itu diuji juga versi **bertingkat**: apakah kesalahan naik sedikit demi sedikit seiring jarak 1→5, loop 1→4, dan lintasan makin panjang (regresi logistik). Kalau iya, kesimpulan tidak bergantung pada ambang.

**Catatan papan kecil:** di 6×6, network dengan beberapa blok sudah "melihat" seluruh papan. Jadi non-lokal **bukan** berarti di luar jangkauan network, tetapi network harus **menggabungkan banyak petak berjauhan** sepanjang lintasan.

## 4. Kenapa perlu kontrol
Posisi bisa sulit karena **DTW panjang**, **satu-satunya langkah menang**, atau **bidak banyak**. Kalau kelompok non-lokal kebetulan berisi lebih banyak posisi seperti itu, agen terlihat lemah di non-lokal padahal lemah di posisi sulit. Karena itu perbandingan dilakukan **di dalam kelompok yang setara** (DTW, jumlah langkah menang, jumlah bidak sama).

Sampel acak didominasi posisi mudah (lebih dari 90% bisa langsung menangkap), jadi set uji **diperkaya posisi sulit** dan ditambah posisi dari permainan agen sendiri.

## ✍️ Untuk ditulis di buku

```
═══════════════════════════════════════════════
 TAKTIK LOKAL vs NON-LOKAL (H1)
═══════════════════════════════════════════════
LOKAL     : penangkap & target dekat, 1 loop,
            cukup lihat 1 area kecil
NON-LOKAL : penangkap & target jauh / ≥2 loop,
            banyak petak berjauhan harus kosong
Analogi   : LADDER di Go

DASAR
 a. Teori   : CNN merakit pola dari 3×3;
              pola berjauhan lebih sulit
              (ResTNet, lab Ti-Rong Wu, IJCAI 2025)
 b. Geometri: jarak (1–5), loop (1–4),
              panjang lintasan (petak kosong)
 c. Database: TANGKAPAN PENENTU = tangkapan
              pertama pemenang di jalur optimal

DEFINISI
  non-lokal = jarak ≥ 3  ATAU  loop ≥ 2
  lokal     = selain itu
  kelompok 3: langkah biasa → tangkapan non-lokal
              (paling mirip ladder)
  E10: non-lokal 42–50% → kelompok seimbang

(!) Ambang = pilihan peneliti
    → uji juga BERTINGKAT (regresi logistik)
(!) 6×6: bukan "di luar jangkauan network",
    tapi "gabungkan banyak petak berjauhan"

KONTROL
  bandingkan di kelompok setara:
  DTW | jumlah langkah menang | jumlah bidak
  set uji diperkaya posisi sulit
───────────────────────────────────────────────
UJI DIRI
  1. Kenapa "loop capture" saja tidak cukup
     untuk membedakan lokal/non-lokal?
  2. Apa itu tangkapan penentu?
  3. Kenapa perlu analisis bertingkat?
  4. Kenapa perlu kontrol DTW?
═══════════════════════════════════════════════
```

**Jawaban uji diri:**
1. Setiap tangkapan di Surakarta pasti lewat loop, jadi "loop capture" hanya membedakan tangkapan vs langkah biasa.
2. Tangkapan pertama pihak yang menang ketika kedua pihak bermain sempurna menurut database.
3. Ambang (≥3, ≥2) adalah pilihan; kalau kesalahan naik bertahap seiring jarak/loop, kesimpulan tidak bergantung pada ambang.
4. Posisi dengan DTW panjang lebih sulit apa pun geometrinya; tanpa kontrol, efek non-lokal bisa tercampur dengan efek kesulitan.
