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
