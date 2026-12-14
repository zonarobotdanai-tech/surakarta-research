# Rencana 3 Minggu: Belajar → Implementasi → Menjelaskan

**Periode:** 14 Desember 2026 – 3 Januari 2027
**Buffer:** 4–6 Januari · **Kirim email ke Prof. Wu:** 7 Januari · **Deadline ACG (opsional):** 14 Januari (internal), 15 Januari AoE (resmi)

---

## Prinsip

Pelajaran dari presentasi dengan Dr. Lien: **project yang tidak dipahami tidak ada nilainya.** Karena itu setiap hari mengikuti siklus:

| Label | Arti | Porsi waktu |
|---|---|---|
| **[B] Belajar** | Membaca, menonton, mengerjakan contoh di kertas | ±40% |
| **[B+P] Belajar sambil implementasi** | Menerapkan konsep yang baru dipelajari ke kode project | ±40% |
| **[J] Jelaskan** | Menulis jurnal belajar / menjelaskan dengan kata sendiri | ±20% |

**Aturan yang tidak boleh dilanggar:**
1. **Tidak menulis kode untuk konsep yang belum bisa dijelaskan di kertas.** Kerjakan contoh kecil dengan tangan dulu.
2. **Tidak menulis kalimat di proposal yang tidak bisa dipertahankan secara lisan tanpa catatan.**
3. **Jika memakai bantuan AI (termasuk saya), setiap baris kode harus bisa Anda jelaskan.** Peran saya sebaiknya menjadi tutor dan reviewer: menjelaskan, memberi soal, memeriksa kode Anda. Bukan menulis seluruh project untuk Anda.
4. **Jurnal belajar harian** (`jurnal.md`, 5–10 baris): apa yang dipelajari, apa yang masih bingung, satu pertanyaan untuk besok.
5. **Ujian lisan setiap akhir minggu:** rekam video 10 menit menjelaskan materi minggu itu, lalu jawab daftar pertanyaan uji tanpa catatan. Jika ada yang gagal, ulangi materi itu sebelum lanjut.

---

## Minggu 1 (14–20 Des): Fondasi teori dan aturan game

**Tujuan:** paham teori game search dan aturan Surakarta, lalu punya implementasi aturan yang benar.

| Tanggal | Tugas | Output |
|---|---|---|
| **14 Des** | **[B]** Aturan Surakarta secara presisi: langkah biasa, tangkapan lewat loop, aturan akhir permainan dan seri. Mainkan 3–5 partai dengan papan kertas, sendiri atau dengan teman. | Catatan aturan + daftar pertanyaan aturan yang belum jelas |
| **15 Des** | **[B]** Russell & Norvig (AIMA), bab *Adversarial Search and Games*: game tree, minimax, alpha-beta. Kerjakan minimax pada pohon kecil di kertas. | Contoh tangan minimax/alpha-beta |
| **16 Des** | **[B+P]** Representasi papan dan generator langkah biasa. **[B]** Pelajari cara mengetes kode (unit test, `pytest`). | Kode langkah biasa + test |
| **17 Des** | **[B]** Gambar kedua loop (dalam dan luar) di kertas, lalu telusuri beberapa tangkapan dengan tangan. **[B+P]** Implementasi tangkapan lewat loop. | Generator tangkapan + test dari contoh tangan |
| **18 Des** | **[B]** Konsep *perft* (menghitung jumlah langkah legal per kedalaman) untuk memverifikasi generator langkah. **[B+P]** Implementasi perft dan partai acak ribuan kali tanpa crash. | Angka perft + laporan partai acak |
| **19 Des** | **[B]** Wikipedia *Endgame tablebase* dan *Retrograde analysis*, lalu Thompson (1986) secukupnya. **[B]** Pelajari kombinatorika C(n,k): kenapa posisi ≤ 6 bidak ±270 juta? Hitung ulang sendiri. | Hitungan ruang state versi Anda sendiri |
| **20 Des** | **[J]** Tulis draf Bagian 1 proposal (aturan + motivasi). **Cek literatur:** apakah sudah ada endgame database Surakarta (laporan Olympiad, ICGA Journal)? **Ujian lisan Minggu 1.** | Draf Bagian 1, catatan literatur, video |

**Pertanyaan uji Minggu 1** (jawab tanpa catatan):
1. Apa beda minimax dan alpha-beta? Kenapa alpha-beta menghasilkan nilai yang sama?
2. Jelaskan dengan gambar: kapan sebuah tangkapan lewat loop sah dan kapan tidak?
3. Bagaimana Anda tahu generator langkah Anda benar?
4. Kenapa 6x6 penuh tidak bisa di-solve? Dari mana angka 7,6 × 10¹⁶ itu?
5. Apa itu endgame database dan apa gunanya?

---

## Minggu 2 (21–27 Des): Retrograde analysis dan database pertama

**Tujuan:** paham dan bisa membangun endgame database, dimulai dari bidak paling sedikit.

| Tanggal | Tugas | Output |
|---|---|---|
| **21 Des** | **[B]** Retrograde analysis di kertas: ambil papan kecil buatan (misal 3x3, 1 vs 1 bidak), beri label menang/kalah/seri dengan tangan dari posisi akhir ke belakang. **[B]** Baca Romein & Bal (2003, Awari). | Contoh retrograde manual |
| **22 Des** | **[B]** *Combinatorial number system* (Wikipedia): cara memberi nomor unik setiap posisi. **[B+P]** Implementasi fungsi indeks dan kebalikannya, lalu tes bolak-balik. | Fungsi index ↔ posisi + test |
| **23 Des** | **[B+P]** Retrograde untuk 1 vs 1 dan 2 vs 1 di papan 6x6. Mulai dengan versi sederhana (iterasi maju berulang sampai stabil) yang mudah dipahami, baru dioptimalkan. | Database pertama |
| **24–25 Des** | *(Libur Natal, target ringan.)* **[B+P]** Verifikasi: untuk posisi acak, bandingkan nilai database dengan alpha-beta biasa. **[J]** Jurnal: apa saja bug yang ditemukan dan kenapa terjadi? | Laporan verifikasi |
| **26 Des** | **[B+P]** Perluas ke 2 vs 2, lalu ke total 5 atau 6 bidak jika waktu dan memori cukup. Catat waktu dan memori. | Tabel hasil nyata |
| **27 Des** | **[J]** Analisis: material mana yang menang, berapa langkah terpanjang menuju menang. Tulis draf Bagian 4–5 proposal. **Ujian lisan Minggu 2.** | Draf Bagian 4–5, video |

**Pertanyaan uji Minggu 2:**
1. Jelaskan retrograde analysis pada contoh papan kecil Anda, langkah demi langkah.
2. Kenapa database dibangun dari jumlah bidak paling sedikit ke paling banyak?
3. Bagaimana posisi yang "seri karena berulang" muncul dalam algoritma Anda?
4. Bagaimana Anda membuktikan database Anda benar?
5. Apa itu *distance-to-win*, dan kenapa nilainya penting?

---

## Minggu 3 (28 Des – 3 Jan): AlphaZero/MiniZero, penulisan, dan latihan dipertanyakan

**Tujuan:** paham hubungan riset Anda dengan riset Prof. Wu, proposal selesai, dan siap ditanya.

| Tanggal | Tugas | Output |
|---|---|---|
| **28 Des** | **[B]** MCTS: Sutton & Barto bagian *Monte Carlo Tree Search*, lalu simulasikan 2–3 iterasi MCTS di kertas. **[B]** Paper AlphaZero (Silver et al., 2018). | Catatan MCTS + AlphaZero |
| **29 Des** | **[B]** Paper MiniZero, lalu buka repo MiniZero di GitHub. Pahami alurnya: di mana environment game didefinisikan dan bagaimana training berjalan. Tidak harus menjalankannya. | Diagram alur MiniZero versi Anda |
| **30 Des** | **[B]** Paper *Game Solving with Online Fine-Tuning* (NeurIPS 2023). Pertanyaan pegangan: apa hubungannya dengan database Anda? **[B+P]** Buat gambar papan dan grafik hasil. | Gambar + grafik |
| **31 Des** | **CHECKPOINT ACG.** Go hanya jika database sudah terverifikasi dan ada temuan menarik tentang game. **[J]** Tulis Bagian 2 (Related Work) dengan kata-kata sendiri. | Keputusan go/no-go |
| **1 Jan** | *(Tahun baru, target ringan.)* **[J]** **Tentukan judul penelitian** dari daftar ide judul (halaman *Research Title* di aplikasi). Lengkapi abstrak, RQ, timeline. Hapus semua TODO. | Judul final + proposal lengkap |
| **2 Jan** | **[P]** Rapikan GitHub: README, cara menjalankan, hasil. Siapkan CV. **[J]** Draf email ke Prof. Wu. | Repo + CV + draf email |
| **3 Jan** | **Simulasi presentasi:** presentasikan proposal 10 menit ke teman/rekan dan minta mereka bertanya sekeras mungkin, seperti Dr. Lien. **Ujian lisan Minggu 3.** | Daftar pertanyaan yang belum bisa dijawab |

**Pertanyaan uji Minggu 3:**
1. Jelaskan 4 tahap MCTS dan peran neural network di AlphaZero.
2. Apa perbedaan AlphaZero dan MuZero?
3. Bagaimana database Anda bisa dipakai untuk mengevaluasi agen MiniZero?
4. Apa hubungan proposal Anda dengan riset Prof. Wu? Sebutkan paper spesifik.
5. Apa kelemahan atau keterbatasan penelitian Anda?
6. Kalau diterima sebagai RA, apa yang Anda kerjakan di bulan pertama?

---

## Buffer dan pengiriman

| Tanggal | Tugas |
|---|---|
| **4–6 Jan** | Perbaiki jawaban yang masih lemah dari simulasi 3 Januari. Baca ulang proposal. Cek semua referensi bertanda "TODO verify". |
| **7 Jan** | **Kirim email ke Prof. Wu:** proposal (PDF), CV, link GitHub, satu pertanyaan teknis spesifik. |
| **7–14 Jan** | *(Hanya jika checkpoint 31 Des = go.)* Kembangkan menjadi paper ACG (maks. 12 halaman, LNCS), lalu submit via EasyChair. |

---

## Daftar bacaan (urut sesuai jadwal)

1. Aturan Surakarta (Wikipedia + aturan Computer Olympiad/ICGA)
2. Russell & Norvig, *Artificial Intelligence: A Modern Approach*, bab Adversarial Search and Games
3. Wikipedia: *Endgame tablebase*, *Retrograde analysis*, *Combinatorial number system*
4. Thompson (1986), *Retrograde Analysis of Certain Endgames*
5. Romein & Bal (2003), *Solving Awari with Parallel Retrograde Analysis*
6. Sutton & Barto, *Reinforcement Learning: An Introduction*, bagian Monte Carlo Tree Search
7. Silver et al. (2018), AlphaZero, *Science*
8. Wu et al. (2025), MiniZero, *IEEE Transactions on Games* + repo GitHub-nya
9. Wu et al. (2023), *Game Solving with Online Fine-Tuning*, NeurIPS
