# Latihan: Representasi Papan 1D dengan Tuple

**Tujuan:** bisa menyimpan posisi Surakarta sebagai `tuple` 36 elemen, memindahkan bidak tanpa mengubah tuple (copy-make), dan menghasilkan langkah biasa dengan tabel tetangga.

**File:**
- `papan.py`: kerangka fungsi. **Anda yang mengisi.**
- `test_papan.py`: 35 test yang menjadi "kunci jawaban". Jangan diubah.

**Cara kerja:**
```bash
cd latihan/representasi-1d
python -m pytest -v -k level1     # kerjakan Level 1 dulu sampai hijau
python -m pytest -v -k level2     # lalu Level 2, dan seterusnya
python -m pytest -v               # akhirnya: semua harus lulus (35 passed)
```

Saat awal, semua test **gagal** dengan `NotImplementedError`. Itu normal: fungsinya belum diisi.

---

## Sebelum coding: kerjakan di kertas (aturan no. 1 rencana Anda)

1. Hitung `to_index(3, 4)` dan `to_coord(27)` dengan tangan.
2. Tulis posisi awal sebagai deretan 36 angka (0 = kosong, 1 = Hitam, 2 = Putih).
3. Petak 5 dan petak 6 berselisih 1. Kenapa mereka **bukan** tetangga? Bagaimana kode Anda mencegahnya?
4. Di posisi awal, berapa langkah biasa yang dimiliki Hitam? Hitung per bidak di baris 4. Kenapa bidak di baris 5 tidak punya langkah?

## Level 1: koordinat ↔ indeks
`to_index`, `to_coord`, `in_board`.
Petunjuk: `indeks = baris × 6 + kolom`, dan kebalikannya `divmod`.

## Level 2: membuat posisi
`empty_position`, `initial_position`, `count`, `to_string`.
Petunjuk: tuple bisa dibuat dengan perkalian, misalnya `(0,) * 36`, dan bisa disambung dengan `+`.

## Level 3: copy-make
`place`, `apply_move`.
Ingat analogi foto: **salin ke list → ubah → potret lagi jadi tuple.** Test akan mengecek bahwa posisi lama tidak ikut berubah.

## Level 4: tetangga dan langkah biasa
`build_neighbors`, `normal_moves`, `all_normal_moves`.
Petunjuk: untuk setiap petak, coba 8 arah `(dr, dc)` dari `(-1,-1)` sampai `(1,1)` kecuali `(0,0)`, lalu pakai `in_board`.

---

## Pertanyaan untuk dijawab setelah selesai (tanpa melihat kode)

1. Kenapa `build_neighbors()` cukup dipanggil **sekali** di awal program?
2. Apa yang terjadi kalau `apply_move` mengubah list tanpa menyalinnya dulu? Test mana yang akan gagal?
3. Kenapa `test_level2_posisi_bisa_jadi_key_dictionary` akan gagal jika posisi disimpan sebagai `list`?
4. Tangkapan lewat lintasan **belum** ada di latihan ini. Fungsi mana yang nanti perlu ditambah, dan data tetap apa yang perlu dihitung sekali di awal (seperti `NEIGHBORS`)?

Kalau sudah lulus semua, kirim `papan.py` Anda untuk di-review.

---

# Level 5: Tangkapan lewat lintasan (`tangkapan.py`)

**Butuh:** Level 1–4 sudah lulus. **Jalankan:** `python -m pytest -v -k level5`

### Kerjakan di kertas dulu (test Level 5 berisi kunci jawabannya)

1. Susun urutan 24 petak **lintasan luar**, mulai dari (2,0) ke kanan. Apakah cocok dengan pola di docstring `build_circuit`?
2. Telusuri Contoh A, B, dan C dari pelajaran, ditambah:
   - Hitam di (2,0), Putih di (0,2). Sah? Lewat lintasan mana?
   - Hitam di (1,2), Putih di (1,3) dan (2,2). Jalan langsung tidak sah, tapi ada jalan lain. Lewat mana?
3. Kenapa bidak di pojok tidak pernah bisa menangkap?

### Fungsi

| Fungsi | Isi |
|---|---|
| `opponent` | Lawan dari pemain |
| `build_circuit(k)` | Urutan 24 indeks lintasan k (1 = dalam, 2 = luar) |
| `passes_loop(p, arah)` | Apakah satu langkah dari posisi p melewati loop |
| `captures_from` | Semua tangkapan satu bidak, sebagai `set` |
| `all_captures` | Semua tangkapan satu pemain |
| `all_moves` | Langkah biasa + tangkapan |

Perhatikan tiga jebakan yang sudah dibahas: **petak persilangan muncul dua kali**, **petak asal dianggap kosong**, dan **pakai `set` supaya tidak dobel**.

---

# Level 6: Perft dan random games (`perft.py`)

**Butuh:** Level 1–5 sudah lulus. **Jalankan:** `python -m pytest -v -k level6`, lalu `python perft.py`

| Fungsi | Isi |
|---|---|
| `winner` | Siapa yang menang (lawan tidak punya bidak), atau `None` |
| `perft` | Jumlah jalur langkah sampai kedalaman tertentu |
| `divide` | Perft per langkah pertama, untuk mencari bug |
| `random_game` | Satu permainan acak dengan pemeriksaan invariant |

**Angka acuan** (Hitam jalan duluan):

| Posisi | perft(1) | perft(2) | perft(3) | perft(4) |
|---|---|---|---|---|
| Awal | 16 | 256 | 5.382 | 111.122 |
| B: Hitam (1,0); Putih (1,3) | 6 | 44 | 247 | |
| M: Hitam (4,0) (4,2) (3,3) (5,4); Putih (1,1) (2,2) (1,4) | 25 | 603 | 14.580 | |

Jika angka Anda berbeda, **jangan langsung mengubah kode**. Pakai `divide` untuk menemukan cabang yang salah, lalu telusuri posisi itu dengan tangan.

### Laporan untuk jurnal (output hari ke-5)

Jalankan `python perft.py`, lalu catat:
- Angka perft 1–4 Anda.
- Dari 1000 permainan acak: berapa yang selesai karena semua bidak tertangkap, berapa karena tidak ada langkah, dan berapa yang mencapai batas ply.
- Rata-rata panjang permainan acak. Bandingkan dengan sekitar 54 ply untuk permainan antar-program kuat (Winands). Kenapa berbeda?
- Bug apa saja yang ditemukan oleh test atau perft, dan kenapa terjadi?

---

# Level 7: Indexing posisi (`indexing.py`)

**Butuh:** Level 1–4 sudah lulus. **Jalankan:** `python -m pytest -v -k level7`, lalu `python indexing.py`

**Tujuan:** setiap posisi dalam satu kelas materi (b Hitam, w Putih) mendapat **nomor unik** 0 … jumlah posisi − 1, dan nomor itu bisa dibalik lagi menjadi posisi. Nomor ini adalah **alamat kotak** di endgame database: hasil MENANG/KALAH/SERI posisi bernomor 826 disimpan di kotak 826.

Ingat: **rank = nomor urut** sebuah himpunan petak di daftar semua himpunan yang diurutkan secara colex (petak terbesar dibandingkan dulu). **Unrank** adalah kebalikannya. Rumusnya, untuk petak c₁ < c₂ < … < c_k:

```
rank = C(c_k, k) + ... + C(c_2, 2) + C(c_1, 1)
```

Setiap suku menghitung **berapa himpunan yang datang sebelum** himpunan ini di tingkat itu.

### Kerjakan di kertas dulu (test Level 7 berisi kunci jawabannya)

1. **Segitiga Pascal.** Tulis C(n, k) untuk n = 0 … 7. Cek: C(7, 2) = 21 dan C(6, 3) = 20.
2. **Daftar colex.** Tulis kesepuluh himpunan 2 petak dari petak {0, 1, 2, 3, 4}, urutkan secara colex, lalu beri nomor 0–9. Cocokkan nomornya dengan rumus rank.
3. **Rank dengan tangan.** Hitung rank {1, 3}, {0, 1, 5}, dan {2, 4, 6}. Untuk setiap suku, tulis dalam kalimat: "ada … himpunan sebelum saya karena …".
4. **Unrank dengan tangan.** Hitung `unrank(28, k=3)` dan `unrank(10, k=3)`. Jebakan di soal kedua: setelah mengambil c₃, sisanya 0. Berapa c₂ dan c₁? Ingat C(c, k) = 0 jika c < k.
5. **Indeks posisi.** Hitam di petak {3, 7}, Putih di petak {12}.
   - rank_H = rank {3, 7} = ?
   - Buang petak 3 dan 7 dari papan, lalu nomori ulang. Petak 12 menjadi nomor berapa? (Ini `compress`.)
   - rank_P = ?
   - indeks = rank_H × C(34, 1) + rank_P = ?
6. **Ukuran database.** Hitung `class_size` untuk 1 vs 1, 2 vs 1, 2 vs 2, dan 3 vs 3. Jika setiap posisi (dengan giliran) disimpan dalam 2 bit (cukup untuk M/K/S), berapa MB yang dibutuhkan kelas 3 vs 3?

### Fungsi

| Sub-level | Fungsi | Isi |
|---|---|---|
| 7a | `build_binomial` | Tabel C(n, k) dengan segitiga Pascal (dibuat sekali, seperti `NEIGHBORS`) |
| 7b | `rank_subset`, `unrank_subset` | Himpunan petak ↔ nomor |
| 7c | `squares_of`, `compress`, `expand` | Daftar petak berisi bidak tertentu; nomor petak setelah petak Hitam dibuang, dan kebalikannya |
| 7d | `class_size`, `position_index`, `index_to_position`, `state_index`, `state_from_index` | Nomor posisi lengkap, dengan dan tanpa giliran |

Fungsi `binom(n, k)` sudah jadi. Fungsi itu memakai tabel dari `build_binomial`, jadi kerjakan 7a dulu.

### Test terpenting

`test_level7_semua_posisi_kelas_kecil` mengecek kelas 1 vs 1, 2 vs 1, dan 1 vs 2 secara **lengkap**:
- setiap posisi mendapat nomor di rentang yang benar;
- **tidak ada nomor yang dipakai dua kali** (tidak ada tabrakan);
- **semua nomor terpakai** (tidak ada celah);
- `index_to_position` mengembalikan posisi yang sama.

Jika test ini hijau, fungsi indeks Anda **bijektif**. Itulah syarat endgame database: satu posisi, satu kotak.

### Pertanyaan setelah selesai (tanpa melihat kode)

1. Kenapa petak Putih harus di-`compress` dulu sebelum di-rank? Apa yang salah jika langsung `rank_subset(petak Putih)`?
2. Kenapa `state_index` memakai `2 * indeks + giliran`? Hubungkan dengan `to_index` (baris × 6 + kolom) di Level 1.
3. Database untuk 23 Desember adalah kelas 1 vs 1 dan 2 vs 1. Berapa ukuran array-nya jika setiap posisi dengan giliran disimpan dalam 1 byte?
4. Posisi yang dicerminkan (misalnya kiri ↔ kanan) punya nilai yang sama. Bagaimana sifat ini nanti bisa dipakai untuk **memperkecil** database?
