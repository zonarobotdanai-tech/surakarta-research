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

---

# Level 8: Endgame database pertama (`database.py`)

**Butuh:** Level 1–7 sudah lulus. **Jalankan:** `python -m pytest -v -k level8`, lalu `python database.py` (sampai 3 bidak) atau `python database.py 4`.

**Tujuan:** menghitung nilai **pasti** (MENANG / KALAH / SERI) dan jarak (DTW, dalam ply) untuk **setiap** keadaan di kelas 1 vs 1, 2 vs 1, dan 1 vs 2 di papan 6×6. Ini output to-do 23 Desember dan langkah pertama K1.

Algoritmanya **sama persis** dengan latihan `retrograde-kertas`, dengan tiga tambahan:

| Latihan kertas | Database Surakarta |
|---|---|
| (p, q) tanpa warna | keadaan = posisi + giliran, dialamatkan dengan `state_index` (Level 7) |
| M-1 = lawan bersebelahan | tangkapan bidak **terakhir** lawan = menang langsung |
| semua langkah di papan yang sama | tangkapan **bukan terakhir** pindah ke kelas yang lebih kecil, yang nilainya **sudah jadi**. Karena itu kelas dibangun urut: 1 vs 1, lalu 2 vs 1 dan 1 vs 2, dan seterusnya. |

Lapis demi lapis untuk n = 1, 2, 3, …:
- **MENANG-n**: ada **satu** langkah ke keadaan KALAH-(n−1) bagi lawan;
- **KALAH-n**: **semua** langkah menuju keadaan MENANG bagi lawan, dan yang terjauh adalah MENANG-(n−1);
- yang tidak pernah berlabel = **SERI** (pengulangan, atau tidak punya langkah sah).

Satu jebakan: anak dari kelas yang lebih kecil sudah punya jarak sejak awal, misalnya KALAH-6. Jadi lapis yang kosong **belum tentu** berarti selesai. Algoritma baru boleh berhenti jika lapis kosong **dan** n sudah melewati jarak terjauh anak dari kelas lain (`max_exit`).

### Hasil (dari `python database.py`)

| Kelas | Keadaan | MENANG | SERI | KALAH | MENANG terjauh | KALAH terjauh |
|---|---|---|---|---|---|---|
| 1 vs 1 | 2.520 | 67,0% | 26,7% | 6,3% | 3 ply | 2 ply |
| 1 vs 2 | 42.840 | 53,3% | 15,2% | 31,5% | 7 ply | 6 ply |
| 2 vs 1 | 42.840 | 53,3% | 15,2% | 31,5% | 7 ply | 6 ply |

Persentase dihitung dari sudut pandang **pemain yang giliran jalan**.

### Cara membuktikan database benar (`test_database.py`)

1. **Uji konsistensi** (RESEARCH_BRIEF, K1) untuk setiap keadaan:
   - MENANG-n punya anak KALAH-(n−1), dan tidak ada anak KALAH yang lebih dekat;
   - KALAH-n: semua anak MENANG, dan yang terjauh MENANG-(n−1);
   - SERI tidak punya anak KALAH, dan punya anak SERI (atau tidak punya langkah).
2. **Simetri warna:** kelas 2 vs 1 dan 1 vs 2 harus sama setelah warna ditukar.
3. **Search maju** (minimax dengan memo, tanpa memakai database) dari **setiap** keadaan 1 vs 1 dan 2 vs 1. MENANG-n harus bisa dipaksakan dalam n ply tetapi tidak dalam n−1 ply. Ini juga isi to-do 24 Desember (verifikasi terhadap search).

### Pertanyaan (untuk oral check minggu 2)

1. Kenapa kelas 1 vs 1 harus selesai **sebelum** 2 vs 1? Apa yang terjadi pada `children_of` jika urutannya dibalik?
2. Di 1 vs 1, 26,7% keadaan SERI. Hubungkan dengan papan cincin di latihan kertas: kenapa dua bidak sendirian sering tidak bisa saling menangkap?
3. Kenapa label lapis n ditulis **setelah** semua keadaan diperiksa (list `new`), bukan langsung? Apa yang bisa salah pada jarak DTW jika ditulis langsung?
4. 2 vs 1 dan 1 vs 2 punya persentase yang sama persis. Kenapa? Bagaimana ini bisa menghemat waktu dan memori?
5. Bagaimana Anda tahu database ini benar? Sebutkan ketiga cara pengecekan di atas dan apa yang dibuktikan masing-masing.
