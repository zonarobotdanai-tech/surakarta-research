# Kunci Jawaban: Retrograde Analysis di Kertas

Buka file ini **hanya setelah** Bagian A dan B selesai dikerjakan.

Semua label di bawah dihitung dengan program yang menjalankan algoritma yang sama persis (putaran a lalu b), lalu diperiksa ulang.

Notasi: (p, q) berarti p = petak yang giliran jalan, q = petak lawan. Jarak n dihitung dalam ply, termasuk ply tangkapan.

---

## Bagian A: Garis lurus

**A1.** 5 × 4 = **20 posisi**.

**A2.** M-1 = posisi yang petaknya bersebelahan, ada **8**:
(0,1) (1,0) (1,2) (2,1) (2,3) (3,2) (3,4) (4,3)

**A3.** Putaran demi putaran:

| Putaran | K baru (a) | M baru (b) |
|---|---|---|
| 1 | (0,2) K-2, (4,2) K-2 | (1,4) M-3, (3,0) M-3 |
| 2 | (1,3) K-4, (3,1) K-4 | (0,3) M-5, (4,1) M-5 |
| 3 | (0,4) K-6, (2,0) K-6, (2,4) K-6, (4,0) K-6 | — |
| 4 | — | — (berhenti) |

Contoh perhitungan (0,2) di putaran 1: satu-satunya langkah adalah 0 → 1, yang menghasilkan (2,1). Posisi (2,1) berlabel M-1 bagi lawan. Karena **semua** langkah (hanya satu) menuju M, hasilnya K-(1+1) = **K-2**.

**A4.**

| p \ q | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | — | M-1 | K-2 | M-5 | K-6 |
| **1** | M-1 | — | M-1 | K-4 | M-3 |
| **2** | K-6 | M-1 | — | M-1 | K-6 |
| **3** | M-3 | K-4 | M-1 | — | M-1 |
| **4** | K-6 | M-5 | K-2 | M-1 | — |

Ringkasan: 12 M, 8 K, **0 S**.

**A5.**
1. **Tidak ada seri.** Papannya berupa garis tanpa putaran (tanpa siklus). Bidak yang dikejar akhirnya terdesak ke ujung dan tidak bisa lari, jadi setiap posisi berakhir menang atau kalah.
2. **(0,4) K-6: yang jalan kalah setelah 6 ply.** Satu permainan terbaik dari kedua pihak:

   | Ply | Langkah | Posisi sesudahnya | Label |
   |---|---|---|---|
   | 1 | saya 0→1 (satu-satunya langkah) | (4,1) | M-5 bagi lawan |
   | 2 | lawan 4→3 | (1,3) | K-4 bagi saya |
   | 3 | saya 1→0 (1→2 lebih cepat kalah: (3,2) M-1) | (3,0) | M-3 bagi lawan |
   | 4 | lawan 3→2 | (0,2) | K-2 bagi saya |
   | 5 | saya 0→1 (satu-satunya langkah) | (2,1) | M-1 bagi lawan |
   | 6 | lawan 2→1 menangkap | | lawan menang |
3. Karena wajib jalan, bidak yang jalan bisa terpaksa **mendekat** ke lawan, lalu lawan menangkap. Ini *zugzwang*: lebih baik pass, tetapi pass tidak diizinkan. Ini juga menunjukkan kenapa label harus selalu menyimpan informasi **siapa yang giliran**.
4. **Ya.** Papan simetris jika dicerminkan (petak i ↔ petak 4−i), jadi label (p, q) = label (4−p, 4−q). Contohnya (0,2) = (4,2) = K-2. Di Surakarta, simetri seperti ini bisa **mengurangi ukuran database** (lihat RESEARCH_BRIEF, uji simetri).

---

## Bagian B: Cincin dengan ekor

**B1.** Tetangga: 0:{1,4}, 1:{0,2}, 2:{1,3}, 3:{2,4}, 4:{3,0,5}, 5:{4}.
Jumlah posisi: 6 × 5 = **30**.

**B2.** M-1 ada **12**:
(0,1) (0,4) (1,0) (1,2) (2,1) (2,3) (3,2) (3,4) (4,0) (4,3) (4,5) (5,4)

**B3.**

| Putaran | K baru (a) | M baru (b) |
|---|---|---|
| 1 | (5,0) K-2, (5,3) K-2 | (1,5) M-3, (2,5) M-3 |
| 2 | — | — (berhenti) |

Sisanya, yaitu **14 posisi**, tidak pernah berlabel, jadi **S**:
(0,2) (0,3) (0,5) (1,3) (1,4) (2,0) (2,4) (3,0) (3,1) (3,5) (4,1) (4,2) (5,1) (5,2)

**B4.**

| p \ q | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| **0** | — | M-1 | S | S | M-1 | S |
| **1** | M-1 | — | M-1 | S | S | M-3 |
| **2** | S | M-1 | — | M-1 | S | M-3 |
| **3** | S | S | M-1 | — | M-1 | S |
| **4** | M-1 | S | S | M-1 | — | M-1 |
| **5** | K-2 | S | S | K-2 | M-1 | — |

Ringkasan: 14 M, 2 K, **14 S**.

**B5.**
1. **(0,2) S.** Saya di 0 dan bisa jalan ke 1 atau 4. Langkah ke 1 menghasilkan (2,1), dan lawan langsung menangkap, jadi langkah itu buruk. Langkah ke 4 menghasilkan (2,4), yang berlabel S. Dari sana, lawan juga hanya punya langkah aman yang menjaga jarak. Kedua bidak terus berkejaran mengelilingi cincin dengan jarak tetap, dan tidak ada yang bisa memaksa yang lain mendekat. Posisi S selalu punya **minimal satu langkah ke S** dan **tidak punya langkah ke K**.
2. **Cincin memberi jalan untuk lari.** Di garis lurus, bidak yang dikejar akhirnya terdesak ke ujung. Di cincin, ia bisa terus berputar. Siklus pada graf permainan membuat seri menjadi mungkin.
3. Petak 5 hanya punya **satu** tetangga. Bidak di sana tidak punya pilihan: dari (5,0) dan (5,3) ia terpaksa jalan ke 4, yang bersebelahan dengan lawan, sehingga kalah (K-2). Ini mirip pojok Surakarta: petak dengan sedikit pilihan gerak itu lemah. Bedanya, pojok Surakarta (Ca) justru aman dari tangkapan lewat loop, tetapi juga tidak bisa menyerang.
4. Lintasan Surakarta berbentuk cincin, jadi bidak yang kalah jumlah sering bisa terus menghindar. Karena itu **seri kemungkinan besar sering muncul** di endgame dengan sedikit bidak, terutama 1 vs 1. Ini sebaiknya diperiksa dan dilaporkan di hasil K1 (persentase M/S/K per kelas materi).

---

## Bagian C

1. Ini minimax. Saya memilih langkah terbaik bagi saya, jadi **satu** langkah ke posisi kalah-bagi-lawan sudah cukup untuk menang. Saya baru dianggap kalah jika **semua** pilihan saya buruk, karena saya pasti memilih langkah lain kalau ada yang tidak kalah.
2. Setiap putaran yang tidak berhenti memberi label pada **minimal satu** posisi baru, dan label tidak pernah dicabut. Jumlah posisi terbatas (20 atau 30), jadi paling banyak sebanyak itu putaran sebelum berhenti.
3. **(2,1)** berarti saya di 2, lawan di 1, dan giliran saya. Langkah sebelumnya dilakukan **lawan**, yang tiba di petak 1 dari tetangga 1 yang kosong. Tetangga 1 adalah {0, 2}, dan 2 sedang saya tempati, jadi lawan datang dari **0**. Satu langkah sebelumnya, giliran lawan di petak 0 dan saya di petak 2, ditulis **(0,2)**. Jadi induknya hanya **(0,2)**. Cek maju: dari (0,2), langkah 0→1 menghasilkan (2,1). ✓
4. Cara maju memeriksa **semua** posisi di setiap putaran. Dengan jutaan posisi dan puluhan putaran, ini sangat boros. Cara mundur hanya memeriksa **induk** dari posisi yang **baru** berlabel di putaran sebelumnya, yaitu posisi yang memang mungkin berubah label. Pekerjaannya sebanding dengan jumlah posisi, bukan jumlah posisi × jumlah putaran.
5. Tangkapan membawa permainan ke kelas materi dengan **satu bidak lebih sedikit**. Supaya nilai sebuah tangkapan bisa langsung dibaca, database kelas yang lebih kecil itu harus **sudah selesai**. Database kelas kecil itulah pengganti "posisi akhir" (Langkah 1) untuk kelas yang lebih besar. Urutannya: 1 vs 1, lalu 2 vs 1, lalu 2 vs 2, dan seterusnya.
