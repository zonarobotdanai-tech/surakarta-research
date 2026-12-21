# Kunci Jawaban Level 7: Indexing

Cocokkan dengan jawaban kertas Anda **setelah** mengerjakannya sendiri. Semua angka di sini juga diperiksa oleh `test_indexing.py`.

---

## Soal kertas

### 1. Segitiga Pascal (n = 0 … 7)

| n \ k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 0 | 1 | | | | | | | |
| 1 | 1 | 1 | | | | | | |
| 2 | 1 | 2 | 1 | | | | | |
| 3 | 1 | 3 | 3 | 1 | | | | |
| 4 | 1 | 4 | 6 | 4 | 1 | | | |
| 5 | 1 | 5 | 10 | 10 | 5 | 1 | | |
| 6 | 1 | 6 | 15 | **20** | 15 | 6 | 1 | |
| 7 | 1 | 7 | **21** | 35 | 35 | 21 | 7 | 1 |

Setiap angka = angka di atasnya + angka di kiri atasnya. Contoh: C(7,2) = C(6,1) + C(6,2) = 6 + 15 = 21.

### 2. Daftar colex, himpunan 2 petak dari {0, 1, 2, 3, 4}

Bandingkan petak **terbesar** dulu:

| Rank | Himpunan | | Rank | Himpunan |
|---|---|---|---|---|
| 0 | {0, 1} | | 5 | {2, 3} |
| 1 | {0, 2} | | 6 | {0, 4} |
| 2 | {1, 2} | | 7 | {1, 4} |
| 3 | {0, 3} | | 8 | {2, 4} |
| 4 | {1, 3} | | 9 | {3, 4} |

Cek dengan rumus: {2, 4} = C(4,2) + C(2,1) = 6 + 2 = 8. ✓

### 3. Rank dengan tangan

| Himpunan | Perhitungan | Rank |
|---|---|---|
| {1, 3} | C(3,2) + C(1,1) = 3 + 1 | **4** |
| {0, 1, 5} | C(5,3) + C(1,2) + C(0,1) = 10 + 0 + 0 | **10** |
| {2, 4, 6} | C(6,3) + C(4,2) + C(2,1) = 20 + 6 + 2 | **28** |

Dalam kalimat, untuk {2, 4, 6}:
- ada **20** himpunan yang ketiga petaknya di bawah 6 (semua di petak 0–5);
- ada **6** himpunan yang petak terbesarnya 6, tetapi dua petak lainnya di bawah 4;
- ada **2** himpunan dengan petak 6 dan 4, tetapi petak terkecilnya di bawah 2, yaitu {0,4,6} dan {1,4,6}.

### 4. Unrank dengan tangan

**unrank(28, k = 3):**

| i | c terbesar dengan C(c, i) ≤ sisa | sisa |
|---|---|---|
| 3 | C(6,3) = 20 ≤ 28 < C(7,3) = 35, jadi c = 6 | 8 |
| 2 | C(4,2) = 6 ≤ 8 < C(5,2) = 10, jadi c = 4 | 2 |
| 1 | C(2,1) = 2 ≤ 2 < C(3,1) = 3, jadi c = 2 | 0 |

Hasil: **{2, 4, 6}**.

**unrank(10, k = 3)** (soal jebakan):

| i | c terbesar dengan C(c, i) ≤ sisa | sisa |
|---|---|---|
| 3 | C(5,3) = 10 ≤ 10 < C(6,3) = 20, jadi c = 5 | **0** |
| 2 | sisa 0: mulai dari c = 1, karena C(1,2) = 0 ≤ 0 tetapi C(2,2) = 1 > 0. Jadi c = 1 | 0 |
| 1 | mulai dari c = 0, karena C(0,1) = 0 ≤ 0 tetapi C(1,1) = 1 > 0. Jadi c = 0 | 0 |

Hasil: **{0, 1, 5}**. Saat sisa sudah 0, petak-petak berikutnya otomatis menjadi petak terkecil yang mungkin (1, lalu 0). Ini terjadi karena C(c, i) = 0 untuk c < i.

### 5. Indeks posisi Hitam {3, 7}, Putih {12}

- rank_H = rank {3, 7} = C(7,2) + C(3,1) = 21 + 3 = **24**
- Petak 12 setelah petak 3 dan 7 dibuang: ada 2 petak terbuang di depannya, jadi 12 − 2 = **10** (compress)
- rank_P = rank {10} = C(10,1) = **10**
- indeks = 24 × C(34,1) + 10 = 24 × 34 + 10 = **826**

### 6. Ukuran database

| Kelas | Posisi | Dengan giliran |
|---|---|---|
| 1 vs 1 | 36 × 35 = 1.260 | 2.520 |
| 2 vs 1 | 630 × 34 = 21.420 | 42.840 |
| 2 vs 2 | 630 × 561 = 353.430 | 706.860 |
| 3 vs 3 | 7.140 × 5.456 = 38.955.840 | 77.911.680 |

Kelas 3 vs 3 dengan 2 bit per keadaan: 77.911.680 × 2 bit = 155.823.360 bit = 19.477.920 byte, sekitar **19,5 MB**.

---

## Pertanyaan refleksi

**1. Kenapa petak Putih harus di-`compress` dulu?**
Putih hanya bisa berada di 36 − b petak, sehingga rank Putih harus berada di 0 … C(36−b, w) − 1. Tanpa compress, rank Putih bisa mencapai C(36, w) − 1, yang **lebih besar** dari lebar "baris" di rumus `rank_H × C(36−b, w) + rank_P`. Akibatnya, posisi dari satu "baris" Hitam meluber ke baris berikutnya dan **bertabrakan** dengan posisi lain di kotak yang sama. Selain itu, ada kotak yang tidak pernah terpakai.

**2. Kenapa `state_index` memakai `2 × indeks + giliran`?**
Polanya sama dengan `baris × 6 + kolom` di Level 1, dengan lebar baris = 2. Nomor posisi berperan sebagai "baris", dan giliran (0 atau 1) sebagai "kolom". Setiap posisi mendapat dua kotak berdampingan, dan `divmod(s, 2)` memisahkannya lagi.

**3. Ukuran array database 23 Desember dengan 1 byte per keadaan:**
1 vs 1 = 2.520 byte, 2 vs 1 = 42.840 byte, dan 1 vs 2 = 42.840 byte. Totalnya **88.200 byte, kurang dari 0,1 MB**.

**4. Bagaimana simetri bisa memperkecil database?**
Posisi yang hanya berbeda karena dicerminkan atau diputar punya nilai yang sama, jadi cukup satu **wakil** dari setiap kelompok simetri yang disimpan. Saat mencari sebuah posisi, ubah dulu posisi itu ke wakilnya, lalu baca nilainya. Ini bisa memperkecil database hingga sekitar 8 kali jika semua simetri persegi berlaku. **Namun, cek dulu** simetri mana yang benar-benar memetakan lintasan dalam dan luar ke lintasan yang sama (lihat uji simetri di RESEARCH_BRIEF).
Ada juga **simetri warna**: kelas 2 vs 1 dengan Hitam jalan sama dengan kelas 1 vs 2 dengan Putih jalan setelah warna ditukar. Ini sudah diperiksa di `test_level8_simetri_warna`, dan berarti setengah dari kelas yang tidak seimbang tidak perlu disimpan.
