# RINGKASAN — Wu, Guei, Wei, Shih, Chin, Wu (2023), Game Solving with Online Fine-Tuning (NeurIPS 2023). Kode: rlg.iis.sinica.edu.tw/papers/neurips2023online-fine-tuning-solver

Catatan materi untuk paper Online Fine-Tuning. Ditulis oleh Claude, 24 Des 2026. Tulis ringkasan versi Anda sendiri di kolom **My notes**.

## 1. MASALAH

- **Menyelesaikan** (*solving*) permainan lebih sulit daripada **menguasainya**: solver harus menemukan balasan menang untuk **semua** langkah lawan, termasuk langkah yang sangat buruk.
- Self-play AlphaZero hanya bermain di sekitar "jalur kuat kedua pemain". Posisi akibat langkah buruk **tidak pernah ditemui** (*out-of-distribution*), sehingga heuristik network sangat tidak akurat di sana. Posisi seperti itu muncul di seluruh pohon pembuktian.
- Kutipan inti: *"AlphaZero-based heuristics can be highly inaccurate when evaluating these out-of-distribution positions."*
- Contoh lain di paper: semua program mirip AlphaZero gagal menyelesaikan soal hidup-mati dari buku *Igo Hatsuyoron*; dugaannya, soal sespesifik itu jarang muncul saat training.

## 2. BAHAN DASAR

- **Proof Cost Network (PCN)**: network yang dilatih dengan cara AlphaZero, tetapi value head-nya menebak **biaya pembuktian** (log jumlah posisi yang perlu diperiksa), bukan peluang menang. Alasannya: network AlphaZero tidak membedakan dua langkah yang sama-sama menang, padahal yang satu bisa jauh lebih cepat dibuktikan.
- **Solver terdistribusi**: satu **manager** + banyak **worker**.
  - Manager menelusuri pohon dari posisi awal dengan MCTS (PUCT). Daun yang dianggap mudah (biaya < ambang) dikirim sebagai **job**.
  - Worker adalah solver yang membuktikan job dalam batas waktu, atau melapor *unknown*. Manager dan worker memakai bobot PCN yang sama.

## 3. IDE UTAMA: ONLINE FINE-TUNING TRAINER (OFT)

Selama pembuktian berjalan, sebuah **trainer** terus melatih ulang PCN (θ₀ → θ₁ → θ₂ …). Manager dan worker langsung memakai versi terbaru (sekitar setiap 120 detik).

| Metode | Data | Cara pakai |
|---|---|---|
| **SP: solved positions** | Posisi yang baru **terbukti** di pohon manager (maks. 1.000 terbaru) | 10% sampel training diambil dari sini dengan target biaya = 0; 90% dari self-play biasa |
| **CP: critical positions** | **Daun** di jalur seleksi terbaru manager, yaitu posisi yang **sedang** dikerjakan | Trainer menjalankan **self-play mulai dari posisi itu**, jadi network belajar tepat di wilayah yang sedang dibuktikan |

- Network **"melupakan"** wilayah yang sudah terbukti (*catastrophic forgetting*), dan menurut penulis itu justru **baik**: heuristik hanya perlu akurat di bagian yang sedang dikerjakan, dan hasil yang sudah terbukti tetap tersimpan di pohon manager.

## 4. PERBAIKAN PEMBAGIAN JOB

- **Virtual solving**: job yang sedang dikerjakan dianggap terbukti sementara, supaya manager tidak mengirim pekerjaan ganda.
- **Top-k selection**: di node AND (semua anak harus dibuktikan), pilih acak di antara k anak teratas (k = 4) supaya lebih banyak job jalan paralel.
- **Hanya node AND yang dijadikan job**: node OR diperluas sendiri oleh manager, sehingga manager mendapat 1 ply melihat ke depan.

## 5. HASIL (16 pembukaan 7×7 Killall-Go, 9 GPU 1080Ti)

- Rata-rata **23,54% waktu** dan **21,69% node** dibanding solver tanpa fine-tuning (4,61× lebih sedikit node).
- **Makin besar masalah, makin besar penghematan.** Pembukaan JA 6,35× lebih cepat (142.115 → 22.384 detik).
- **Masalah kecil** bisa lebih lambat dengan fine-tuning (pembukaan SA, SC): biaya trainer tidak sebanding.
- **Contoh perilaku:** network awal memberi langkah A peluang 0,416 dan B hanya 0,133. Baseline menghabiskan 91% usaha di A. Dengan OFT, solver cepat sadar **B jauh lebih mudah dibuktikan**: node turun dari 1,63 miliar ke 136 juta.
- **Manager dan worker harus memakai network yang sama.** Kalau hanya salah satu yang diperbarui, hasilnya bisa lebih buruk dari baseline.

## 6. RELEVANSI UNTUK RISET SAYA

1. **Motivasi saya diakui langsung oleh lab tujuan.** Paper ini *mengakali* kelemahan network di posisi out-of-distribution demi mempercepat solving; riset saya *mengukur* kelemahan itu secara pasti dengan database (di Killall-Go tidak ada kunci jawaban seperti itu). Layak dikutip di Introduction/Related Work proposal.
2. **Data E8 menunjukkan fenomena yang sama.** Aturan K1 (E8-run01): hanya ±2% posisi self-play yang ≤8 bidak. Aturan asli (pilot A): ±14% posisi dan ±90% game sampai ≤8 bidak. **Aturan permainan menentukan seberapa out-of-distribution endgame bagi agen** — variabel menarik untuk K3.
3. **Contoh A vs B = jenis kesalahan yang saya cari**: network memberi prior tinggi ke langkah yang lebih buruk. Mekanismenya sama dengan lingkaran "p kecil → jarang dikunjungi MCTS → π kecil" (catatan vektor, Fase A).
4. **Ide critical positions = arah lanjutan riset saya**: self-play mulai dari posisi database (mis. *ladder* non-lokal), lalu ukur apakah kesalahan non-lokal berkurang. Bedanya, database saya memberi **label pasti**. Sudah dicatat di brief sebagai arah lanjutan; bagus untuk dibicarakan langsung dengan Prof. Ti-Rong Wu.
5. **Tidak relevan**: mesin solver terdistribusi (manager/worker, virtual solving, top-k) — database saya dibuat dengan retrograde dan sudah selesai di satu PC; PCN — riset saya mendiagnosis network AlphaZero biasa.

**Ringkasnya:** paper ini *memperbaiki* kelemahan network di posisi yang jarang dilihat; riset saya *mengukur dan menjelaskan* kelemahan itu dengan ground truth pasti. Keduanya saling melengkapi.

## ✍️ UNTUK DITULIS DI BUKU

- **Out-of-distribution** = posisi yang tidak pernah/jarang ditemui self-play → tebakan network di sana tidak bisa dipercaya.
- **Solving ≠ playing**: solver harus menjawab *semua* langkah lawan, termasuk yang buruk.
- **PCN** = network AlphaZero yang value head-nya menebak *biaya pembuktian*, bukan peluang menang.
- **Manager** membagi pohon menjadi *job*; **worker** membuktikan job dalam batas waktu.
- **OFT** = melatih ulang network *selama* pembuktian, dengan posisi yang sudah terbukti (SP) dan posisi yang sedang dikerjakan (CP).
- Hasil: ±4,6× lebih sedikit node; makin besar masalah, makin besar penghematan.
- **Untuk riset saya:** mereka *memperbaiki* kesalahan network; saya *mengukurnya* dengan database.

## UJI DIRI

1. Kenapa heuristik AlphaZero buruk untuk solving, padahal bagus untuk bermain?
2. Apa bedanya PCN dengan network AlphaZero biasa?
3. Apa beda *solved positions* dan *critical positions* di OFT?
4. Kenapa penulis menganggap "melupakan" itu bukan masalah?
5. Apa angka dari E8 yang menunjukkan endgame Surakarta out-of-distribution bagi agen K1?

**Jawaban:** (1) Solver harus menjawab semua langkah lawan termasuk yang buruk; posisi itu tidak pernah dilihat self-play. (2) Value head PCN menebak biaya pembuktian (log jumlah posisi), bukan peluang menang. (3) SP = posisi yang sudah terbukti, dipakai sebagai target biaya 0 (10% data); CP = daun yang sedang dikerjakan manager, dipakai sebagai titik awal self-play. (4) Heuristik hanya perlu akurat di wilayah yang sedang dibuktikan; hasil yang sudah terbukti tersimpan di pohon manager. (5) Hanya ±2% posisi self-play E8-run01 (iterasi 80) yang ≤8 bidak.
