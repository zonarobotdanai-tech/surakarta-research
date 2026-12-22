# RINGKASAN — Wu dkk. (2024), MiniZero: Comparative Analysis of AlphaZero and MuZero on Go, Othello, and Atari Games (IEEE Transactions on Games). Kode: github.com/rlglab/minizero (yang dipakai: commit 06bcbef, 2026-11-27).

Catatan materi untuk paper MiniZero. Ditulis oleh Claude, 22 Des 2026. Tulis ringkasan versi Anda sendiri di kolom **My notes**.

## 0. ARSITEKTUR FRAMEWORK (III-A)

- Server (manajer iterasi) + self-play worker (MCTS, banyak game paralel, batch GPU) + optimization worker (update network) + data storage.
- Server dan worker berkomunikasi lewat TCP (di satu PC: localhost port 9999). Data storage memakai NFS di lab (banyak mesin); di satu PC cukup folder biasa.
- Semua berjalan di PC sendiri; network hasil training (.pt) milik sendiri. Versi dikunci di satu commit demi reprodusibilitas.

## 1. CARA ALPHAZERO BELAJAR (II-A) — yang akan didiagnosis

- Selection MCTS memakai PUCT: a = argmax Q(s,a) + c_puct·P(s,a)·sqrt(ΣN(s,b))/(1+N(s,a)). Langkah dengan prior P kecil jarang dikunjungi.
- Loss: L = (z − v)² − πᵀ log p + c‖θ‖². Value head v ditarik ke hasil game z; policy head p ditarik ke distribusi kunjungan MCTS π.
- Relevansi: v hanya belajar dari z self-play. Kalau kedua pihak sama-sama buta terhadap satu ancaman, z tidak pernah mengoreksi v. DB memberi v* pasti.

## 2. EMPAT ALGORITMA

- AlphaZero (α0): MCTS + network dua kepala, simulator aturan asli → BASELINE UTAMA.
- MuZero (µ0): network mempelajari model aturan sendiri (representation h, dynamics g, prediction f) → tidak perlu (aturan Surakarta tersedia; menambah sumber kesalahan).
- Gumbel AlphaZero (g-α0): di akar hanya k langkah teratas (Gumbel-Top-k + sequential halving); langkah yang dimainkan = terbaik (bukan sampel π); target policy dari nilai Q → VARIAN KEDUA, murah; menurut laporan Olympiad (Cohen-Solal & Cazenave 2024, 2025) MiniZero di Olympiad memakai Gumbel AlphaZero (belum terkonfirmasi khusus Surakarta).
- Langkah di luar k teratas tidak pernah dicoba di akar (Gumbel).

## 3. MODIFIKASI MINIZERO: ESTIMATED Q UNTUK LANGKAH BELUM DIKUNJUNGI (III-B) — PENTING

- AlphaZero asli: Q = 0 untuk langkah belum dikunjungi. MiniZero (papan): Q̂(s) = Q_Σ(s)/(N_Σ(s)+1) — pesimis, seolah dicoba sekali dan kalah. Tujuannya menghindari eksplorasi seperti BFS. Ablation: jauh lebih kuat (Gbr. 8–9).
- HIPOTESIS untuk riset: langkah menang dengan prior kecil (mis. tangkapan loop jarak jauh yang jarang di self-play) terhambat dua kali (P kecil + Q̂ pesimis) → bisa nyaris tak pernah dikunjungi berapa pun simulasinya. Uji dengan DB: ukur prior p pada langkah menang yang benar.

## 4. PROGRESSIVE SIMULATION (III-C, Algoritma 1)

- Untuk Gumbel: total anggaran simulasi tetap, dibagi sedikit di awal training, banyak di akhir (mis. 2 → 200). Lebih kuat di akhir (Go, Othello), lebih lemah sebelum iterasi 270.
- Alasan yang dikutip: jika evaluasi network masih buruk, planning bisa memperburuk keputusan → mendukung pertanyaan K3 "apakah search memperbaiki kesalahan network?" dan evaluasi di beberapa checkpoint.

## 5. PENGATURAN DAN HASIL (IV)

- Papan: 3 residual block; α0 n=200, g-α0 n=2 / 16; per iterasi 2.000 game self-play + 200 langkah training; replay 40.000 game terakhir; 300 iterasi (600.000 game), batch 1.024.
- Evaluasi: 400 simulasi, 200 game melawan model acuan tetap, Elo, tiap 3.000 langkah training.
- Simulasi lebih banyak umumnya lebih kuat; α0 n=200 > semua varian Gumbel (Go 9×9, Othello).
- Othello: AlphaZero > MuZero (papan berubah drastis tiap giliran → dynamics sulit). Tangkapan loop juga mengubah papan "jauh" → alasan memilih AlphaZero.
- Waktu training sama (Othello): g-α0 n=2 ≈ α0 n=200 (23 s vs 379 s per iterasi) → Gumbel hemat GPU.

## 6. YANG DIAMBIL UNTUK RISET SAYA

- Baseline: AlphaZero, 3 blok, n=200 (tiru pengaturan paper); varian: Gumbel AlphaZero n=16.
- K3: evaluasi p dan v mentah + agen dengan search di beberapa anggaran simulasi, di beberapa checkpoint.
- Hipotesis mekanisme baru: prior kecil + estimated Q pesimis → langkah menang non-lokal jarang dikunjungi (desain lab Prof. Ti-Rong Wu sendiri).
- MuZero dan Atari tidak perlu didalami.
