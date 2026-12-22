# RINGKASAN MCTS — Sutton & Barto (2020), Reinforcement Learning: An Introduction (2nd ed.)

Catatan materi untuk buku Sutton & Barto (bagian MCTS). Ditulis oleh Claude, 22 Des 2026. Tulis ringkasan versi Anda sendiri di kolom **My notes**.

Bagian: §2.7 UCB (hlm. 35–36), §8.10 Rollout (hlm. 183–185), §8.11 MCTS (hlm. 185–188), §16.6 AlphaGo / AlphaGo Zero (hlm. 441–450)

## 1. ROLLOUT ALGORITHM (§8.10)

- Dari posisi sekarang: coba tiap langkah, mainkan sampai selesai berkali-kali dengan rollout policy (sering acak), pilih langkah dengan rata-rata hasil terbaik.
- Rollout = satu permainan cepat sampai habis untuk menebak nilai posisi (istilah dari backgammon: dadu "digulirkan").
- Tujuannya hanya MEMPERBAIKI rollout policy, bukan mencari kebijakan optimal (policy improvement theorem §4.2, mirip satu langkah policy iteration).
- Tidak ada memori jangka panjang: nilai dipakai untuk satu keputusan lalu dibuang.
- Trade-off: rollout policy lebih baik = lebih lambat = simulasi lebih sedikit. Simulasi bisa dipotong dan diberi nilai fungsi evaluasi.

## 2. MCTS = ROLLOUT + POHON YANG TUMBUH (§8.11)

Satu iterasi, diulang selama waktu masih ada:
- Selection: dari akar turun ke daun dengan tree policy (seimbang eksploitasi/eksplorasi, mis. UCB).
- Expansion: tambah satu/lebih anak dari daun (tidak selalu).
- Simulation: mainkan sampai akhir dengan rollout policy.
- Backup: hasil memperbarui nilai rata-rata sisi-sisi pohon yang dilewati; langkah di luar pohon tidak disimpan.
- Langkah akhir: nilai tertinggi atau KUNJUNGAN TERBANYAK (lebih tahan outlier).
- Pohon dipakai ulang: subpohon posisi baru disimpan, sisanya dibuang.
- Inti: MCTS membangun tabel nilai parsial hanya untuk posisi di awal lintasan yang bagus, tanpa fungsi nilai global.
UCB (§2.7): pilih argmax Q(a) + c·sqrt(ln t / N(a)); suku akar = bonus ketidakpastian, aksi jarang dicoba tetap mendapat giliran.


## 3. ALPHAGO ZERO — versi yang dipakai MiniZero (§16.6.2)

- TANPA rollout: simulasi berhenti di daun, daun dinilai value head v dari satu jaringan dua kepala f_θ(s) = (p, v).
- Policy head p mengarahkan eksplorasi di pohon.
- Kutipan kunci: MCTS = "a powerful policy improvement operator" — distribusi kunjungan π lebih baik daripada p mentah.
- Pelatihan dari (s, π, z) self-play: p ditarik ke π, v ditarik ke hasil z; noise pada p untuk eksplorasi; jaringan baru dipakai hanya jika menang dalam 400 partai.
- Input berisi 8 posisi terakhir: aturan pengulangan membuat posisi saja BUKAN state Markov.
- Skala: 1.600 simulasi/langkah, 4,9 juta partai self-play dalam 3 hari.
- AlphaGo (2016) masih mencampur: v = (1−η)·v_θ + η·G (rumus 16.4, G = hasil rollout). AlphaGo Zero membuang rollout dan lebih kuat.
- Rumus PUCT AlphaZero TIDAK ada di buku ini → lihat paper Silver et al. (2017/2018).


## 4. ROLLOUT vs VALUE NETWORK (keduanya menebak, tapi berbeda)

- Cara: rollout MEMAINKAN sampai habis saat itu juga (tidak belajar, lambat); value network MENGINGAT pola dari self-play (belajar, instan).
- Yang ditebak: rollout menebak hasil jika kedua pihak bermain seperti rollout policy (v_π, mis. acak), bukan permainan sempurna. Value network dilatih ke hasil self-play kuat → bisa mendekati v*.
  Contoh: posisi 4v4 menang 35 ply butuh urutan tangkapan tepat; rollout acak bisa melaporkan "seri" — sebanyak apa pun rollout-nya.
- Kesalahan: rollout = noise acak (berkurang dengan banyak simulasi, tapi menuju v_π). Value network = BIAS SISTEMATIS (posisi sama, salah yang sama setiap kali).

## 5. HUBUNGAN DENGAN RISET SAYA

a. Di AlphaZero satu-satunya "kebenaran" di daun adalah value head: kesalahan v langsung ikut di-backup. Ancaman tangkapan loop di luar kedalaman pohon tidak terlihat → bergantung penuh pada v. DB saya memberi v* dan DTW pasti (±17,7 miliar posisi ≤8 bidak) → kesalahan v bisa diukur langsung (inti K3).
b. Uji "policy improvement operator" dengan ground truth: bandingkan p mentah vs π pada 1 / 100 / 1.600 simulasi terhadap langkah optimal DB. Kesalahan non-lokal mana yang diperbaiki pencarian, mana yang tetap?
c. Kemenangan panjang = jalur sempit (35 ply di 4v4, 33 ply di 5v3). MCTS memusatkan simulasi pada lintasan yang AWALNYA tampak bagus → langkah menang yang awalnya tampak buruk bisa jarang dikunjungi. Hipotesis: tingkat kesalahan naik seiring DTW?
d. Rollout acak tidak cocok untuk Surakarta (tidak menemukan urutan tangkapan presisi) → argumen kenapa varian AlphaZero relevan; jembatan ke Winands/SIA yang memperdalam pencarian pada tangkapan.
e. Aturan seri & non-Markov (penting untuk E7): pengulangan dan 50 langkah membuat posisi saja bukan state Markov. DB saya mengabaikan keduanya (posisi tanpa label = seri) → pilih posisi uji yang tidak terpengaruh, atau nyatakan sebagai batasan. Seri = target v 0, porsinya besar (±20% di 4v4); buku hanya membahas menang/kalah.
f. Ide lanjutan (K2, opsional): ganti target z dengan nilai pasti DB untuk posisi ≤8 bidak sebagai ablasi — apakah ground truth eksak mempercepat/memperbaiki pembelajaran?

## 6. UNTUK TUGAS MCTS DI KERTAS

- Pakai posisi 2v1/2v2 kecil dari DB, Q awal 0, c = 1,4; simulasikan 2–3 iterasi.
- Cocokkan langkah pilihan dengan langkah optimal DB → rasakan kapan MCTS dengan sedikit simulasi bisa salah.
