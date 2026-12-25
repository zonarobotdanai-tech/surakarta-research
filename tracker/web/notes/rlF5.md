# Simulasi MCTS saat training: 50 vs 200 (dan angka E9)

Catatan materi, ditulis oleh Claude, 25 Des 2026.

## 1. Apa itu "simulasi"
Setiap kali agen harus melangkah saat self-play, MCTS menjalankan sejumlah **simulasi**. Satu simulasi = satu penelusuran dari posisi sekarang ke bawah pohon: pilih langkah dengan **PUCT**, nilai daunnya dengan **network** (p dan v), lalu kirim nilainya kembali ke atas (backup). Setelah semua simulasi selesai:

**π = jumlah kunjungan tiap langkah / total kunjungan**

π inilah **target belajar policy** (loss −πᵀ log p).

## 2. 50 vs 200 simulasi

| | 50 simulasi | 200 simulasi |
|---|---|---|
| Pohon pencarian | Kecil; hanya beberapa langkah teratas diperiksa dalam | Lebih lebar dan dalam |
| **Kualitas π** (guru policy) | Lebih kasar, mirip tebakan network sendiri | **Lebih akurat**, bisa mengoreksi network |
| Kualitas permainan self-play | Lebih lemah → hasil z lebih "berisik" | Lebih kuat → target value lebih baik |
| Waktu per langkah | 1× | ±4× (network dipanggil 4 kali lebih banyak) |
| 300 iterasi di PC ini | ±16 jam (E9) | ±3–5 hari |

**Inti AlphaZero:** network belajar **meniru π dari MCTS**. MCTS yang lebih teliti = guru yang lebih baik → network bisa lebih kuat per iterasi. Paper MiniZero dan RGSC (lab Prof. Ti-Rong Wu) memakai **200 simulasi**.

## 3. Kenapa riset ini memakai 50
1. Tujuannya **mendiagnosis**, bukan membuat agen terkuat. Yang dibutuhkan: agen yang jelas belajar + checkpoint lemah → kuat. E9 memenuhi keduanya (300 mengalahkan 250, 80–18).
2. Kalau kesalahan non-lokal tetap ada di checkpoint terkuat, itu temuan, berapa pun simulasinya.
3. Waktu: email ke lab 7 Jan.

**Pertanyaan riset lanjutan:** apakah agen yang dilatih dengan 200 simulasi membuat lebih sedikit kesalahan non-lokal? Kalau ya → kelemahan bisa diatasi dengan pencarian lebih dalam **saat training**. Kalau tidak → kelemahannya ada di network. (Bedanya dengan evaluasi "network mentah vs MCTS" di K3: itu efek pencarian **saat bermain**.)

## 4. Angka E9-run01 (training 16 jam, 24–25 Des 2026)

| Besaran | Nilai |
|---|---|
| Iterasi | 300 |
| Game self-play | 300 × 2.000 = **600.000 game** |
| Langkah (posisi) yang dimainkan | **43.869.541** (rata-rata ±73 ply/game) |
| Simulasi MCTS | 43,87 juta × 50 ≈ **2,19 miliar simulasi** |
| Langkah training network | 300 × 200 = 60.000 langkah, batch 1.024 → ±61 juta sampel dilihat |

Setiap simulasi memanggil network sekali, jadi network dievaluasi sekitar 2 miliar kali selama self-play. Inilah kenapa ±98% waktu training habis di self-play, bukan di pelatihan network.

## ✍️ UNTUK DITULIS DI BUKU
- **Simulasi** = satu penelusuran MCTS (PUCT → daun dinilai network → backup).
- **π = kunjungan / total** → target policy. Lebih banyak simulasi → π lebih akurat → guru lebih baik.
- 200 simulasi ≈ 4× lebih lambat dari 50.
- E9: 600 rb game, 43,9 jt langkah, ≈ 2,2 miliar simulasi dalam 16 jam.
- Untuk diagnosis, yang penting agen belajar dan checkpoint lemah → kuat; 200 simulasi = eksperimen pembanding nanti.

## UJI DIRI
1. Apa yang dihitung untuk membentuk π?
2. Kenapa 200 simulasi bisa membuat network lebih kuat, padahal network-nya sama?
3. Berapa kira-kira simulasi yang dijalankan E9?
4. Apa beda "pencarian saat training" dan "pencarian saat bermain"?

**Jawaban:** (1) Jumlah kunjungan tiap langkah dibagi total kunjungan. (2) π lebih akurat → target belajar lebih baik, dan game self-play lebih berkualitas → target value lebih baik. (3) ±2,2 miliar (43,9 juta langkah × 50). (4) Saat training: menentukan kualitas data yang dipelajari network. Saat bermain: membantu network yang sudah jadi memilih langkah lebih baik (dievaluasi di K3).
