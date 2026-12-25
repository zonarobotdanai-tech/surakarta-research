# Research Brief: Percobaan di PC GPU

**Judul riset:** *Exact Surakarta Endgame Solutions as Ground Truth for Diagnosing Non-Local Tactical Errors in AlphaZero-style Agents*

**Status:** rencana percobaan, versi 1 (18 Des 2026). Perbarui dokumen ini setiap kali rencana berubah.

**Aturan main:** semua kode ditulis sendiri. Dokumen ini hanya menjelaskan **apa** yang diuji, **bagaimana** mengukurnya, dan **kapan** sebuah hasil dianggap berhasil.

---

## 0. Ringkasan

| Tahap | Pertanyaan | Hardware utama | Hasil akhir |
|---|---|---|---|
| **K1**: Ground truth | Apa nilai pasti setiap posisi ≤ 8 bidak? | **CPU + RAM** (GPU tidak dipakai) | DB endgame + statistik (✅ selesai, E3.5) |
| **K2**: Agen | Bisakah MiniZero melatih agen Surakarta yang kuat? | **GPU** | Environment Surakarta di MiniZero; checkpoint agen |
| **K3**: Diagnosis | Di mana agen salah? Apakah kesalahan menumpuk pada taktik non-lokal? | GPU (evaluasi) + hasil K1 | Tabel *blunder rate*; uji H1 dan H2 |

**Hipotesis:**
- **H1:** *blunder rate* dan *value error* agen lebih tinggi pada posisi yang **tangkapan penentunya non-lokal** (jarak papan ≥ 3 atau lewat ≥ 2 loop) dibanding posisi yang tangkapan penentunya lokal, dengan kontrol jumlah bidak, nilai, DTW dan jumlah langkah menang. Definisi lengkap di E10.
  - *Catatan (2026-12-23):* definisi lama ("langkah menang hanya tangkapan loop" vs "hanya langkah biasa") dibuang, karena **setiap tangkapan di Surakarta adalah tangkapan loop**; definisi lama hanya membandingkan tangkapan vs langkah biasa.
- **H2:** arsitektur dengan perhatian global (gaya ResTNet) memperkecil selisih *blunder rate* non-lokal vs lokal dibanding ResNet biasa dengan anggaran training yang sama.

---

## 1. Persiapan PC dan aturan pencatatan

### 1.1 Isi spesifikasi PC (wajib, untuk laporan)

| Komponen | Isi |
|---|---|
| CPU (model, jumlah core/thread) | |
| RAM | |
| GPU (model, VRAM) | |
| Penyimpanan kosong | |
| OS | |
| Versi driver NVIDIA / CUDA | |
| Versi Python / compiler C++ | |

### 1.2 Kebutuhan minimum

| Kebutuhan | Untuk apa | Minimum yang disarankan |
|---|---|---|
| RAM | DB ≤ 6 bidak (±266 juta posisi × 1 byte ≈ 266 MB, ditambah struktur kerja) | 16 GB |
| RAM | DB ≤ 7 bidak (±2,4 GB) / ≤ 8 bidak (±17,7 GB pada 1 byte) | 32 GB / 64 GB, hanya kalau ingin diperluas |
| GPU | Training MiniZero | GPU NVIDIA dengan CUDA; VRAM ≥ 8 GB untuk network kecil |
| OS | MiniZero | **Linux.** Cek README `rlglab/minizero`: framework ini dirancang untuk Linux dengan GPU NVIDIA dan berjalan di dalam container. Di Windows, kemungkinan besar butuh **WSL2 + Docker/Podman + NVIDIA Container Toolkit**. Pastikan dulu di E6. |

### 1.3 Aturan pencatatan (berlaku untuk SEMUA percobaan)

Setiap kali menjalankan percobaan, catat:
1. **ID percobaan** (misalnya `E3-run02`), tanggal, dan **git commit hash** kode yang dipakai.
2. **Konfigurasi lengkap**: parameter dan **seed acak**.
3. **Hardware**: PC mana, berapa thread/GPU yang dipakai.
4. **Waktu jalan** dan **puncak memori**.
5. **Output mentah** disimpan sebagai CSV/JSON di `results/<ID>/`. Jangan hanya menyimpan screenshot.
6. Satu baris ringkasan di **log percobaan** (bagian 7).

Struktur folder yang disarankan:
```
research/
  RESEARCH_BRIEF.md     ← dokumen ini
  results/              ← satu subfolder per run, berisi config + output mentah
  notes/                ← catatan analisis
```

Prinsip: **hasil yang tidak bisa diulang tidak boleh masuk paper.** Simpan seed, commit, dan config.

---

## 2. K1: Ground truth (CPU + RAM)

### E1. Verifikasi engine di PC GPU
- **Tujuan:** memastikan generator langkah memberi hasil yang sama persis di PC baru.
- **Langkah:** jalankan semua tes (`pytest`), perft, dan permainan acak.
- **Angka acuan:**

| Posisi | Depth 1 | Depth 2 | Depth 3 | Depth 4 | Depth 5 |
|---|---|---|---|---|---|
| Awal (Hitam jalan) | 16 | 256 | 5.382 | 111.122 | 2.572.484 |
| Posisi B | 6 | 44 | 247 | | |
| Posisi M | 25 | 603 | 14.580 | | |

- **Berhasil jika:** semua angka cocok persis dan semua tes lulus.
- **Kalau gagal:** **berhenti.** Semua percobaan berikutnya bergantung pada E1.

### E2. DB baseline ≤ 4 bidak (versi sederhana)
- **Tujuan:** DB pertama yang **mudah dibuktikan benar**. Dipakai sebagai pembanding untuk versi cepat.
- **Metode:** retrograde dengan iterasi sampai stabil, dibangun per kelas dengan urutan 1v1 → 2v1, 1v2 → 3v1, 2v2, 1v3.
- **Simpan per posisi:** label (MENANG/KALAH/SERI) dan jarak (DTW).
- **Verifikasi:**
  1. **Uji konsistensi** untuk semua posisi: setiap MENANG-n punya minimal satu anak KALAH-(n−1); setiap KALAH-n semua anaknya MENANG, dan minimal satu anaknya MENANG-(n−1); setiap SERI tidak punya anak KALAH dan punya minimal satu anak SERI.
  2. **Cek silang** dengan alpha-beta biasa pada ±10.000 posisi acak yang DTW-nya kecil (≤ 10 ply).
  3. **Jumlah posisi per kelas** cocok dengan rumus C(36,b)·C(36−b,w)·2 (misalnya 1v1 = 2.520 dan 2v2 = 706.860).
- **Output:** tabel per kelas berisi jumlah posisi, % MENANG / SERI / KALAH, DTW terpanjang (dan contoh posisinya), waktu, dan memori.
- **Berhasil jika:** ketiga verifikasi lulus 100%.
- **Catatan:** tentukan dan tulis dulu **aturan seri** (pengulangan / batas langkah tanpa tangkapan). Dalam retrograde murni, posisi yang tidak terlabeli dianggap SERI. Jelaskan di laporan bagaimana ini berhubungan dengan aturan resmi.

### E3. DB cepat ≤ 6 bidak
- **Tujuan:** DB lengkap ±266 juta posisi.
- **Metode:** implementasi cepat dalam **C++** (diputuskan 21 Des 2026), boleh memakai metode counter + un-move. Indeks posisi memakai ranking kombinatorial, ditambah reduksi 8 simetri papan (terbukti di E4-run01: ≤ 6 bidak menjadi ±33,3 juta keadaan).
- **Alasan C++:** MiniZero ditulis dalam C++ (self-play, MCTS, environment) + PyTorch (training). Generator langkah C++ yang sama dipakai untuk database (K1) dan environment Surakarta di MiniZero (E7), sehingga cukup diverifikasi sekali dengan perft dan aturan di K1 dan K2 dijamin identik untuk K3. Implementasi Python (Level 1–8, E2) menjadi acuan pembanding.
- **Verifikasi wajib:**
  1. Untuk semua kelas ≤ 4 bidak, hasilnya **identik** dengan E2 (label dan DTW, posisi per posisi).
  2. Uji konsistensi seperti E2, untuk **semua** posisi ≤ 6 bidak.
  3. Cek silang dengan alpha-beta pada sampel acak.
- **Output:** tabel statistik per kelas (1v1 sampai 3v3), file DB, waktu dan memori per kelas.
- **Berhasil jika:** identik dengan E2 dan uji konsistensi lulus 100%.
- **Pertanyaan menarik untuk dicatat:**
  - Kelas mana yang hampir selalu menang?
  - Apakah ada keuntungan bagi pemain yang sedang jalan?
  - Berapa DTW terpanjang, dan seperti apa posisinya?

### E4. Simetri papan
- **Tujuan:** mengetahui apakah 8 simetri papan (4 rotasi × refleksi) mempertahankan aturan Surakarta.
- **Metode:** untuk setiap simetri, cek bahwa lintasan inner dan outer dipetakan ke lintasan yang sama (urutan dan posisi loop tetap). Lalu cek pada DB: nilai posisi = nilai posisi hasil simetrinya, untuk semua posisi ≤ 4 bidak.
- **Berhasil jika:** semua posisi cocok. Baru setelah itu simetri boleh dipakai untuk menghemat memori.
- **Kalau gagal:** catat simetri mana yang tidak berlaku. Itu juga temuan.

### E5. Varian papan kecil
- **Status (2026-12-23): ditunda menjadi future work, dihapus dari proposal.** Alasannya: aturan 4×4/5×5 tidak standar, engine khusus 6×6, dan waktu sebelum email 7 Jan dipakai untuk metode K3. E8 dilakukan langsung di 6×6 (environment MiniZero sudah identik, E7.1).
- **Langkah 1, definisi aturan (sebelum menghitung apa pun):** tuliskan aturan varian 4×4 (dan 5×5) dengan prinsip yang jelas: bentuk lintasan, letak loop, jumlah dan posisi awal bidak, siapa jalan duluan, aturan seri. Untuk 5×5, putuskan secara eksplisit bagaimana garis tengah diperlakukan.
- **Langkah 2:** verifikasi generator langkah varian dengan perft tulisan tangan untuk posisi-posisi kecil.
- **Langkah 3:** pecahkan **4×4** dengan retrograde penuh. Seluruh ruang posisinya kecil (±4,5 juta posisi untuk 4 bidak per pemain), jadi semua posisi bisa dilabeli.
- **Langkah 4 (opsional):** 5×5 dengan DB + proof-number search / df-pn. Verifikasi hasil df-pn dengan DB pada posisi yang bisa dicek.
- **Output:** nilai posisi awal (pemain pertama menang / pemain kedua menang / seri), panjang permainan sempurna, dan statistik seluruh ruang posisi.
- **Catatan:** varian 4×4 yang sudah dipecahkan penuh adalah **ground truth yang lengkap untuk seluruh permainan**, bukan hanya endgame. Ini sangat berguna untuk K3 versi papan kecil (E8 dan E11).

---

## 3. K2: Agen (GPU)

### E6. Instalasi MiniZero dan reproduksi contoh
- **Tujuan:** memastikan MiniZero berjalan benar di PC ini **sebelum** menambahkan Surakarta.
- **Langkah:** ikuti README `rlglab/minizero`, lalu jalankan training singkat pada game yang sudah didukung (misalnya Othello) dengan konfigurasi kecil.
- **Catat:** cara instalasi yang berhasil (WSL2/Docker/Linux), versi, dan throughput (game self-play per jam, langkah training per jam).
- **Berhasil jika:** training berjalan, loss turun, dan agen hasil training mengalahkan agen acak.
- ✅ **Selesai (E6-run01, 2026-12-23):** Linux + Docker 29.1.3 + NVIDIA Container Toolkit 1.20.3, image `rlglab/minizero:latest` (CUDA 12.9.1, PyTorch 2.9). Uji kewarasan memakai **tictactoe** (agen belajar bermain seri sempurna); throughput diukur langsung di **Surakarta** (aturan asli MiniZero). Self-play ±19.600 game/jam (≈ 98% waktu iterasi), training ±300.000 langkah/jam.

### E7. Environment Surakarta di MiniZero
- **Tujuan:** menambahkan Surakarta (6×6 dan varian kecil) sebagai environment MiniZero.
- **Temuan (2026-12-22): MiniZero sudah punya environment Surakarta** (`minizero/environment/surakarta`, ditambahkan 2024-09-20 oleh lab), tetapi **aturan akhirnya berbeda dengan K1**:

  | Situasi | MiniZero (`surakarta.cpp`) | Database K1 |
  |---|---|---|
  | `env_surakarta_no_capture_plies` (default 50) ply tanpa tangkapan | Game berakhir, **bidak terbanyak menang** (`eval()`) | Seri |
  | Tidak ada langkah legal | **Bidak terbanyak menang** | Seri |
  | Langkah yang menghasilkan posisi yang sudah pernah muncul dalam permainan | **Dilarang** (`isCircularAction`, dipakai di self-play dan MCTS; mirip superko di Go) | Pengulangan = seri |

  Akibatnya, nilai agen MiniZero default **tidak bisa langsung dibandingkan** dengan K1. Contoh: posisi 5v3 yang seri di DB menjadi menang bagi pihak 5 bidak di MiniZero, cukup dengan bertahan 50 ply.
- **Keputusan:**
  1. Untuk agen yang kita latih sendiri, ubah environment agar batas 50 ply dan posisi tanpa langkah legal menjadi **seri**, dan posisi yang berulang mengakhiri permainan dengan **seri** (bukan langkah terlarang), sama dengan K1. Perubahannya kecil, di `eval()`/`getEvalScore()`, `isTerminal()` dan `isLegalAction()`.
  2. Untuk agen yang dilatih dengan aturan asli (misalnya agen Olympiad milik lab), bandingkan **hanya pada posisi yang menurut DB menang atau kalah**, dengan penghitung 50 ply dimulai dari 0.
     - Alasannya: setiap kemenangan paksa di DB selesai dalam ≤ 35 ply, sebelum batas 50 ply. Pihak yang kalah juga tidak punya jalan ke posisi tanpa langkah, karena itu seri di DB dan berarti lebih baik baginya. Jadi nilainya sama di kedua aturan.
     - Kesalahan langkah menang → kalah tetap sah. Menang → seri menurut DB bisa saja tetap menang menurut aturan bidak terbanyak, jadi dicatat terpisah.
  3. Generator langkah MiniZero tetap harus dicocokkan dengan perft E1 (lihat Verifikasi). ✅ **Sudah: E7.1-run01** (aturan gerak/tangkap identik).
  4. ✅ **Keputusan 1 selesai: E7-run01 (2026-12-23).** Pengaturan baru `env_surakarta_draw_rules` di cabang lokal MiniZero `surakarta-k1-rules` (commit `9a03daa`, patch tersimpan di `research/results/E7-run01/minizero_draw_rules.patch`). `true` = batas tanpa tangkapan, tanpa langkah legal, dan posisi berulang menjadi **seri**; mengulang posisi boleh dan langsung mengakhiri permainan. Bawaan `false` = aturan asli, tidak berubah. **Agen yang kita latih (E8, E9) memakai `env_surakarta_draw_rules=true`.**
  - Larangan mengulang posisi tidak mengubah nilai posisi menang/kalah di DB: di jalur optimal DTW turun setiap ply, jadi pihak menang tidak pernah mengulang posisi; larangan bagi pihak kalah hanya mempersempit pilihannya. Untuk posisi seri di DB, larangan ini bisa membuat satu pihak kehabisan langkah lalu diputus dengan bidak terbanyak, jadi tetap dikecualikan untuk agen beraturan asli.
- **Pelajari dulu:** cara environment lain (Othello/Go) diimplementasikan: representasi state, daftar langkah legal, fitur input network, dan kondisi akhir.
- **Keputusan desain yang harus ditulis:**
  1. **Ruang aksi.** Cara langkah dikodekan sebagai indeks, misalnya (petak asal, petak tujuan) = 36 × 36. Tangkapan dan langkah biasa ke petak yang sama perlu dibedakan atau tidak?
  2. **Fitur input.** Bidak sendiri, bidak lawan, giliran. Opsional: riwayat beberapa langkah. Jangan menambahkan fitur "petak yang bisa ditangkap lewat loop", karena itu justru yang ingin diuji apakah dipelajari sendiri oleh network. Catat keputusan ini di laporan.
  3. **Aturan seri dan batas panjang game**, konsisten dengan K1 (lihat temuan di atas: MiniZero memakai bidak terbanyak menang).
- **Verifikasi:** perft lewat environment MiniZero harus **identik** dengan E1. Kalau berbeda, environment-nya salah.
- **Berhasil jika:** perft identik dan permainan acak berjalan sampai selesai tanpa error.

### E8. Pilot training 6×6
- **Diubah (2026-12-23):** semula di varian 4×4, sekarang langsung di **6×6**, karena E5 (papan kecil) ditunda dan environment Surakarta MiniZero sudah identik dengan engine kita (E7.1).
- **Tujuan:** murah dan cepat (beberapa jam, misalnya semalam), untuk memastikan agen Surakarta benar-benar makin kuat dan memperkirakan biaya training penuh (E9).
- **Syarat:** E7 selesai (aturan akhir MiniZero diubah menjadi seri seperti DB), supaya agen pilot dilatih dengan aturan yang sama dengan K1.
- **Langkah:** AlphaZero dengan network kecil (misalnya 3 blok, mengikuti paper MiniZero) dan simulasi sedikit; simpan checkpoint setiap beberapa iterasi.
- **Ukur:**
  - throughput (game self-play per jam, langkah training per jam), dibandingkan dengan angka E6;
  - kurva loss (value dan policy) dan panjang permainan per iterasi;
  - win rate checkpoint terhadap agen acak dan agen "selalu menangkap jika bisa", serta antar checkpoint;
  - **uji awal K3:** akurasi tanda value dan *blunder rate* checkpoint pada sampel kecil posisi DB (E10), dari network mentah. Ini memberi gambaran awal apakah kesalahan bisa diukur.
- **Kegunaan:** dari throughput dan kurva belajar, **perkirakan** waktu GPU untuk E9 dan isi timeline proposal.
- **Berhasil jika:** win rate melawan agen acak > 95% dan naik antar checkpoint; loss turun.

### E9. Training 6×6
- **Langkah:** training penuh dengan konfigurasi yang dicatat. **Simpan checkpoint secara berkala** (misalnya setiap N iterasi), karena K3 membutuhkan agen di berbagai tingkat kekuatan.
- **Ukur:** kekuatan antar checkpoint (round-robin atau Elo), dan kekuatan melawan baseline alpha-beta sederhana buatan sendiri.
- **Kalau sumber daya terbatas:** network lebih kecil dan training lebih pendek tetap sah untuk K3, karena yang diukur adalah **pola kesalahan**, bukan rekor kekuatan. Tulis batasan ini secara jujur.
- **Berhasil jika:** kekuatan naik antar checkpoint, dan checkpoint terakhir mengalahkan baseline alpha-beta dengan jelas.

---

## 4. K3: Diagnosis (GPU untuk evaluasi + DB dari K1)

### E10. Membangun set uji dari DB

**Tulis bagian ini SEBELUM melihat hasil evaluasi apa pun** (pre-registrasi).

**Definisi kategori** (versi 2026-12-23, dipakai di proposal Section "Local and Non-Local Tactics"):

*Tangkapan penentu* = tangkapan pertama pihak yang menang ketika kedua pihak mengikuti jalur optimal DB (pemenang memilih kemenangan tercepat, yang kalah bertahan selama mungkin). Berlaku untuk posisi MENANG dan KALAH. Yang dicatat:
- **jarak papan** penangkap–target (Chebyshev, 1–5);
- **jumlah loop** di jalur tangkap terpendek (1–4);
- **panjang lintasan** dalam petak lintasan (semuanya harus kosong);
- **k** = ply ke berapa tangkapan itu terjadi di jalur optimal.

| Kategori | Definisi |
|---|---|
| **N** (non-lokal) | Tangkapan penentu: jarak ≥ 3 **atau** ≥ 2 loop |
| **L** (lokal) | Selain itu |
| **Q / ladder** (analog *ladder* Go) | **Semua** langkah menang berupa langkah biasa **dan** tangkapan penentunya non-lokal (diperketat 2026-12-23; definisi lama hanya melihat langkah optimal pertama) |
| ↳ **ladder dengan godaan** | Ladder **dan** ada tangkapan legal, yang semuanya bukan langkah menang (menguji apakah agen tergoda menangkap) |

Analisis tambahan: *blunder rate* sebagai fungsi bertingkat dari jarak, jumlah loop dan panjang lintasan (regresi logistik, kontrol yang sama).

**Hasil distribusi (E10-run01):** non-lokal 42–50% dari posisi menang; tangkapan penentu langsung (k = 0) di 91–96%; langkah optimal biasa 4–10%; langkah menang unik 0–20% tergantung kelas. Jadi kelompok N/L seimbang, tetapi sampel seragam didominasi posisi mudah.

**Pengambilan sampel:**
- Ambil sampel acak dari DB untuk setiap kategori. Seimbangkan menurut **kelas bidak** (3v3 … 4v4, 5v3), **nilai** dan **DTW** (kelompok 2–5, 6–11, 12–19, ≥ 20 ply) serta **jumlah langkah menang** (unik vs banyak), supaya perbedaan L vs N tidak disebabkan oleh tingkat kesulitan lain.
- **Perkaya posisi sulit:** langkah menang unik, DTW panjang, dan kategori Q. Tambahkan juga posisi ≤ 8 bidak yang muncul di permainan agen sendiri.
- **Ukuran sampel:** untuk mendeteksi beda *blunder rate* 5% vs 8% (α = 0,05, power 0,8) dibutuhkan ±1.100 posisi per kelompok. **Target: ≥ 2.000 posisi per kategori** per kondisi.
- Buang posisi yang memiliki tepat satu langkah legal.

### E11. Evaluasi agen

**Definisi blunder:**
- Dari posisi **MENANG**: memilih langkah ke anak yang **bukan** KALAH (kemenangan hilang).
- Dari posisi **SERI**: memilih langkah ke anak MENANG bagi lawan.

**Metrik:**

| Metrik | Arti |
|---|---|
| *Blunder rate* | % posisi di mana langkah pilihan agen adalah blunder |
| Akurasi policy | % posisi di mana langkah dengan probabilitas policy tertinggi adalah langkah menang |
| Akurasi tanda value | % posisi di mana tanda output value (+/0/−) sesuai label DB |
| Error value per DTW | Bagaimana akurasi berubah seiring jarak ke kemenangan |

**Kondisi evaluasi (faktor):**
- **Search:** network mentah (policy argmax, tanpa MCTS), MCTS dengan simulasi 16 / 64 / 256 / 800.
- **Checkpoint:** minimal 3 (awal, tengah, akhir training).
- **Kategori posisi:** L / N / Q, ditambah variabel bertingkat jarak, loop, panjang lintasan.

**Kontrol papan kecil (4×4, E5):** ditunda bersama E5; evaluasi hanya di 6×6.

### E12. Uji H1
- **Uji:** dua proporsi (*blunder rate* L vs N), untuk setiap kondisi. Laporkan **selang kepercayaan 95%** dan besar efek (selisih atau rasio).
- **Koreksi uji berganda:** karena banyak kondisi diuji, pakai koreksi Holm atau Bonferroni.
- **Kriteria keputusan (ditulis sekarang, bukan setelah melihat hasil):**
  - **H1 didukung** jika *blunder rate* L > N secara signifikan setelah koreksi pada **sebagian besar** kondisi, termasuk network mentah.
  - **H1 tidak didukung** jika tidak signifikan, atau L ≤ N. Laporkan dengan tegas, misalnya: "Contrary to the ladder analogy, non-local captures are not harder for the agent."
  - **Hasil campuran:** misalnya L > N hanya tanpa search, lalu hilang dengan MCTS. Laporkan apa adanya. Ini juga temuan (search menutupi kelemahan network).
- **Peringatan yang harus diingat:** papan 6×6 kecil, dan receptive field CNN menutup seluruh papan setelah beberapa layer. Kalau H1 terbukti, penjelasannya harus berupa **bentuk lintasan yang membelok**, bukan jarak semata.

### E13. Uji H2 (setelah H1, opsional di tahap awal)
- **Tujuan:** apakah arsitektur dengan perhatian global (gaya ResTNet) mengurangi *blunder rate* pada kategori L.
- **Desain:** latih dua agen dengan **anggaran yang sama** (jumlah game self-play, jumlah parameter sebanding, seed berbeda). Satu memakai ResNet biasa, satu memakai blok campuran Residual + Transformer. Pelajari dulu paper dan kode ResTNet dari halaman proyek lab Prof. Wu.
- **Ukur:** E11 untuk kedua agen. Uji selisih *blunder rate* L di antara keduanya.
- **Idealnya:** ≥ 2 seed per arsitektur, supaya perbedaannya bukan kebetulan satu run.

### E14. Agen + database sebagai pembanding (tambahan, setelah E9)
- **Tujuan:** mengukur **seberapa mahal** kesalahan endgame network dalam permainan sungguhan. Ini menjawab pertanyaan "apakah kesalahan yang ditemukan di K3 benar-benar memengaruhi hasil?".
- **Desain:** adu agen murni (network + MCTS) melawan agen yang sama, tetapi **membaca database** di posisi ≤8 bidak. Database juga dipakai di perbatasan: di posisi 9 bidak, setiap tangkapan langsung masuk ke posisi 8 bidak yang nilainya pasti, jadi search bisa memakai nilai itu di daun. Pakai pengadu E8 (`engine/scripts/e8_match.py`), warna bergantian, aturan yang dipakai E9.
- **Ukur:** selisih win rate dan berapa persen game yang hasilnya berubah setelah masuk ≤8 bidak.
- **Catatan:** ini **pembanding**, bukan pengganti. Inti K3 tetap mengukur network **tanpa** database; agen yang membaca database tidak pernah salah di ≤8 bidak, jadi tidak ada lagi yang bisa didiagnosis.
- **Masuk proposal** hanya jika hasilnya ada dan selisihnya besar (cukup satu kalimat di motivasi K3).

### Arah lanjutan (bukan bagian rencana sekarang)
- **Database untuk melatih network.** Pakai nilai database sebagai target value (atau fine-tuning dengan posisi database) lalu ukur apakah kesalahan non-lokal berkurang. Ini mengubah agen, bukan mendiagnosisnya, jadi baru masuk akal setelah H1 terbukti. Dekat dengan ide *online fine-tuning* lab Prof. Ti-Rong Wu (Wu dkk., NeurIPS 2023, `wu-gsoft.pdf`): heuristik AlphaZero salah di posisi yang jarang dilihat self-play (E8-run01: hanya ±2% posisi self-play sudah ≤8 bidak). Cocok dibicarakan langsung dengan lab, tidak ditulis sebagai janji di proposal.
- **Pencarian adversarial terhadap database.** Cari posisi ≤8 bidak tempat agen paling salah, lalu cek apakah posisi itu non-lokal. Database memberi label yang benar, sehingga hambatan utama metode *state adversarial* di tempat lain tidak ada di sini.

---

## 5. Risiko dan rencana cadangan

| Risiko | Tanda | Rencana cadangan |
|---|---|---|
| MiniZero sulit dijalankan di Windows | E6 gagal | Pakai WSL2/Docker, atau dual-boot Linux. Kalau tetap buntu, jalankan K3 dengan implementasi AlphaZero sederhana sendiri di 4×4 dan laporkan. |
| Training 6×6 terlalu lama | Perkiraan dari E8 melebihi waktu yang tersedia | Network lebih kecil, simulasi lebih sedikit, Gumbel AlphaZero, atau training lebih pendek (pola kesalahan tetap bisa diukur) |
| Agen hampir sempurna (blunder ≈ 0) | E11: blunder < 0,1% di semua kategori | Pakai network mentah, checkpoint awal, simulasi sedikit, dan posisi DTW panjang; kurva "kapan kesalahan hilang" tetap informatif |
| Aturan MiniZero ≠ K1 | Agen menilai posisi seri di DB sebagai menang/kalah | Ubah `eval()` agar seri (agen sendiri); untuk agen lab, batasi evaluasi ke posisi menang/kalah di DB (lihat E7) |
| DB salah | Uji konsistensi gagal | Jangan lanjut ke K3. Bandingkan dengan E2 per kelas untuk mencari bug. |
| Sampel kategori L terlalu sedikit | E10: posisi L < 2.000 | Gabungkan kelompok DTW, atau perluas ke DB ≤ 7 bidak |
| Hasil tidak bisa diulang | Angka berubah saat dijalankan ulang | Cek seed, commit, dan config (bagian 1.3) |

---

## 6. Urutan kerja dan titik keputusan

```
E1 ──► E2 ──► E3 ──► E4
              │
              └──► E5 (4×4)
E6 ──► E7 ──► E8 (pilot 6×6) ──► E9 (6×6 penuh)
                            │
E3 + E5 ───────────────────►┴──► E10 ──► E11 ──► E12 ──► E13
```

| Titik keputusan | Pertanyaan | Jika YA | Jika TIDAK |
|---|---|---|---|
| Setelah E1 | Perft cocok? | Lanjut | Perbaiki dulu; jangan lanjut |
| Setelah E3 | DB identik dengan E2 dan konsisten? | Lanjut ke K3 | Cari bug |
| Setelah E8 | Perkiraan waktu 6×6 masuk akal? | Jalankan E9 | Perkecil konfigurasi atau fokus ke papan kecil |
| Setelah E11 | Ada kesalahan yang bisa diukur? | Uji H1 (E12) | Naikkan kesulitan (lihat tabel risiko) |

Perkiraan waktu: K1 ±2–4 bulan, K2 ±3–6 bulan, K3 ±3–6 bulan. Revisi angka ini setelah E3 dan E8, karena keduanya memberi data waktu nyata.

---

## 7. Log percobaan

Tambahkan satu baris setiap kali menjalankan percobaan.

| ID run | Tanggal | Commit | Config / seed | Hasil singkat | Lulus? | Catatan |
|---|---|---|---|---|---|---|
| E1-run01 | 2026-12-21 | e963fb1 | perft posisi awal d1–5, B d1–3, M d1–3; 1000 random games, seed 2026 | semua 11 angka perft cocok; 1000/1000 game selesai capture-all, rata-rata 241 ply | ✅ | `research/results/E1-run01/` |
| E2-run01 | 2026-12-21 | e963fb1 | ≤ 4 bidak; cek silang 10.000 sampel DTW ≤ 10 + 1.000 SERI, seed 2026; 1 thread | 1.737.540 keadaan; konsistensi 0 gagal; cek silang 0 beda; ukuran kelas cocok; bangun 82 s, puncak memori ±1 GB (3,8 GB termasuk search verifikasi) | ✅ | `research/results/E2-run01/`; DB di `latihan/representasi-1d/db/` (tidak di-commit) |
| E4-run01 | 2026-12-21 | 1a4156f | 8 simetri persegi; DB ≤ 4 bidak dari E2-run01; cek langkah ≤ 3 bidak; proyeksi Burnside ≤ 6 bidak | 8/8 simetri berlaku: lintasan & loop OK, langkah beda 0/88.200, database beda 0/1.737.540 per simetri; orbit langsung = Burnside; ≤ 6 bidak: 265.883.268 → 33.260.236 wakil (7,99×); 152 s | ✅ | `research/results/E4-run01/` |
| E3.1-run01 | 2026-12-21 | d37044f | C++20 g++ 13.3 Release; cek silang 20.000 posisi acak + posisi dari 300 random games, seed 2026 | perft C++ cocok semua 11 angka acuan (perft(5) 0,03 s); 91.559 posisi, 2.403.302 langkah (222.100 tangkapan): 0 beda dengan Python; unit test + build ASan/UBSan bersih | ✅ | `research/results/E3.1-run01/` |
| E3.2-run01 | 2026-12-21 | c409da4 | C++20 g++ 13.3 Release, 1 thread; 50.000 posisi acak (1–12 bidak per pihak), seed 2026; verify semua kelas ≤6 bidak | indeks penuh C++ = Python: 0 beda dari 50.000; bolak-balik indeks↔papan 0 gagal untuk 132.941.634 posisi; invariansi 8 simetri 0 gagal; jumlah wakil = Burnside E4 untuk 15/15 kelas (265.883.268 → 33.260.236 keadaan, 7,99×); total 150 s | ✅ | `research/results/E3.2-run01/` |
| E3.3-run01 | 2026-12-21 | f5fa73c | C++20 g++ 13.3 Release, OpenMP 16 thread; un-move + benih tangkapan, reduksi 8 simetri; cek silang 2.000 menang/kalah (DTW ≤ 9) + 300 SERI, seed 2026 | DB ≤ 6 bidak: 33.260.236 keadaan wakil (= 265.883.268 keadaan), build 148 s, puncak 884 MB; ≤ 4 bidak identik dengan E2 (0 beda dari 1.737.540, label + DTW); konsistensi 0 gagal dari 33.260.236; cek silang search maju 0 beda; statistik ≤ 4 bidak = E2; DTW terpanjang 3v3 = 23 ply, 2v4 = 21 ply | ✅ | `research/results/E3.3-run01/` |
| E3.4-run01 | 2026-12-21 | df033ca | C++20 g++ 13.3 Release, OpenMP 16 thread; sama dengan E3.3, max 7 bidak; cek silang 2.000 menang/kalah (DTW ≤ 9) + 300 SERI, seed 2026 | DB ≤ 7 bidak: 296.265.556 keadaan wakil (≈ 2,37 × 10⁹ keadaan), build 837 s, puncak 5,0 GB, file 848 MB; ≤ 4 bidak identik dengan E2 (0 beda dari 1.737.540); konsistensi 0 gagal dari 296.265.556; cek silang 0 beda; statistik = E2 (12 baris) dan = E3.3 (30 baris); DTW terpanjang 3v4/4v3 = 29 ply; 1v6/6v1: pihak 6 bidak yang jalan menang 100 %; total 28,5 menit | ✅ | `research/results/E3.4-run01/` |
| E3.5-run01 | 2026-12-21 | d018518 | C++20 g++ 13.3 Release, OpenMP 16 thread; resume dari DB E3.4 (≤ 7) + 1v7, 2v6 dari run pertama yang dihentikan (0cdff32, memori 16,7 GB); pendahulu per potongan; cek silang 2.000 + 300, seed 2026 | DB ≤ 8 bidak: 2.217.991.012 keadaan wakil (= 17.741.751.348 keadaan), build kelas 8 bidak 9.716 s (4v4: 4.017 s), puncak build 6,9 GB, puncak semua tahap 13,6 GB, file 11 GB; ≤ 4 bidak identik dengan E2; konsistensi 0 gagal dari 2.217.991.012; cek silang 0 beda; statistik = E2, E3.3, E3.4; DTW terpanjang 4v4 = 35 ply; total 3 j 37 m | ✅ | `research/results/E3.5-run01/` |
| E6-run01 | 2026-12-23 | 50dd862 | MiniZero `06bcbef`, image `rlglab/minizero:latest` (CUDA 12.9.1, torch 2.9), RTX 5080; tictactoe AZ 5 iterasi × 200 game; Surakarta AZ bawaan (50 simulasi, 1 blok × 256, 2.000 game + 500 langkah training batch 1.024 per iterasi), 3 iterasi | Build tictactoe + Surakarta berhasil. **Tictactoe:** 9 s, loss value 0,59 → 0,16, panjang game → 8,9, hasil rata-rata → 0 (seri sempurna). **Surakarta:** self-play ±6 menit 8 s per 2.000 game (≈ 19.600 game/jam, ≈ 3,4 juta posisi/jam), training 500 langkah ±6 s (≈ 300.000 langkah/jam); panjang game rata-rata 173–178 ply (min 50: berakhir aturan 50 ply tanpa tangkapan, maks 420); loss policy 3,60 → 3,39, akurasi policy 6,0% → 6,8%, loss value ±0,83 (datar, wajar setelah 3 iterasi). Perkiraan kasar 300 iterasi: ±31 jam (50 simulasi, 1 blok); lebih lama dengan 3 blok/200 simulasi, diukur di E8 | ✅ | `research/results/E6-run01/` |
| E7.1-run01 | 2026-12-22 | ed322e7 | MiniZero `06bcbef` (surakarta.cpp apa adanya, dikompilasi di host g++ 13.3 -O2, stub boost iostreams); 100.000 posisi acak + 1.000 permainan acak, seed 2026 | Perft acuan E1 identik (awal d1–d5 s.d. 2.572.484, B d1–3, M d1–3); daftar langkah identik dengan surakarta_movegen_dump: 0 beda dari 336.154 posisi (8.910.527 langkah, 837.683 tangkapan). Catatan: larangan mengulang posisi MiniZero membuang 256 simpul di awal d4 dan 9.222 di d5; 34 s, puncak 375 MB | ✅ | `research/results/E7.1-run01/` |
| E7-run01 | 2026-12-23 | 4fc6827 | MiniZero `surakarta-k1-rules` @ `9a03daa` (pengaturan `env_surakarta_draw_rules`); alat `engine/tools/minizero_rules.cpp` (sumber MiniZero + engine kita); 20.000 posisi DB per kelas (3v3, 4v4, 5v3), seed 2026 | **Lulus.** 8 skenario buatan (buntu, 50 ply, pengulangan, habis bidak; kedua aturan) PASS. Perft MiniZero = acuan engine kita untuk semua posisi acuan dan kedua aturan; aturan asli tetap sama dengan E7.1 (awal d4 110.866, d5 2.563.262); aturan K1: d1–d4 = E1 mentah, d5 2.568.388. Jalur optimal DB untuk 51.349 posisi menang/kalah selesai tepat DTW ply dengan pemenang benar di **kedua** aturan (0 gagal). 8.651 posisi seri dengan langkah penjaga seri berakhir seri dengan aturan K1 (0 gagal; hampir semua lewat pengulangan, 60 lewat 50 ply). 57 s, puncak 4,5 GB. Build container ulang berhasil | ✅ | `research/results/E7-run01/` |
| E10-run01 | 2026-12-23 | f35770f | DB E3.5 (≤8 bidak); 500.000 keadaan wakil acak per kelas (3v3, 4v3, 4v4, 5v3, 6v2), seed 2026; tangkapan penentu = tangkapan pertama pihak menang di jalur optimal | Non-lokal (jarak Chebyshev ≥3 atau ≥2 loop): 42–50% posisi menang, jadi kelompok lokal/non-lokal seimbang. Jarak ≥3: 37–44%; ≥2 loop: 19–25%. Tangkapan penentu langsung (k=0) di 91–96% posisi menang acak; langkah optimal berupa langkah biasa hanya 4–10%. Langkah menang unik: 20% (3v3), 15% (4v4), ~0% (6v2). Tiap sel DTW × unik × lokal/non-lokal di 4v4 berisi ≥99 posisi (DTW 12–19: 11.795–17.039). 83 s, puncak 4,5 GB | ✅ | `research/results/E10-run01/` |
| E10-run02 | 2026-12-23 | 02de4a0 | Sama dengan E10-run01, 1.000.000 keadaan wakil per kelas; kolom baru: jumlah tangkapan legal, jumlah langkah menang berupa tangkapan | Ladder (semua langkah menang biasa + non-lokal): 0,6–1,4% posisi menang (3v3 9.143, 4v3 5.262, 4v4 4.205, 5v3 3.513, 6v2 6.989). **Ladder dengan godaan:** 3v3 4.528, 4v3 1.851, 4v4 2.522, 5v3 497, 6v2 84 (total ±9.500). Definisi lama 1,4–4,2%. Cek konsistensi: 27.577 posisi ladder (3v3, 4v4) semuanya k ≥ 1 dan langkah optimal biasa, 0 pelanggaran. 161 s, puncak 4,5 GB | ✅ | `research/results/E10-run02/` |
| E8-run01 | 2026-12-23/24 | b4ea6a0 | Pilot 6×6, MiniZero `surakarta-k1-rules`, aturan K1, AlphaZero 3 blok, 50 simulasi, 2.000 game + 500 langkah/iterasi, 80 iterasi (terputus di iter 8, dilanjutkan) | Training jalan (~4,7 menit/iterasi): akurasi policy 6,8% → 34,1%, loss policy 3,59 → 2,74, loss value 0,58 → 0,19, panjang game 152 → 79 ply. **Masalah:** seri 54% → 88%; di iter 80 penyebab akhir: pengulangan 64%, 50 ply 25%, wipeout 7%; 744 dari 1.769 game seri berakhir dengan 24 bidak utuh. Posisi ≤8 bidak hanya 2,0% (iter 1: 12,9%). Adu checkpoint pertama ternyata **tidak valid** (bug seed `e8_match.py`: 100 game = 2 game unik); diulang dengan seed unik: 20 vs 0 = 29/67/4, 20 vs 10 = 17/77/6, 80 vs 20 = 25/75/0, 80 vs 60 = 19/81/0 (menang/seri/kalah). **Kesimpulan:** iterasi 80 memang lebih kuat (tidak pernah kalah), tetapi aturan pengulangan K1 membuat 75–81% game seri; kekuatan sulit diukur. Usulan: pilot singkat aturan asli MiniZero vs pengulangan-dilarang sebelum E9 | ⚠️ | `research/results/E8-run01/` |
| E8-run02 | 2026-12-24 | 6020b0b | Pilot aturan **asli MiniZero** (50 ply / buntu = bidak terbanyak menang, pengulangan dilarang), pengaturan lain sama dengan E8-run01, 20 iterasi | ~7,5 menit/iterasi. Iter 20: seri self-play 7,8%, 89,7% game sampai ≤8 bidak (14,4% posisi), akurasi policy 9,5%. Adu (seed unik): 20 vs 0 = 88/11/1, 20 vs 10 = 85/12/3 | ✅ | `research/results/E8-run02/`, `E8-eval-ulang/` |
| E8-run03 | 2026-12-24 | 6020b0b | Pilot **pengulangan dilarang** (50 ply / buntu = seri), MiniZero `surakarta-k1-rules @ 59cade3`, 20 iterasi | ~7,9 menit/iterasi. Iter 20: seri self-play 30,1% (380 dari 602 game seri dengan 24 bidak utuh, semuanya karena 50 ply), 69,8% game sampai ≤8 bidak (11,9% posisi). Adu: 20 vs 0 = 51/45/4, 20 vs 10 = 56/34/10 | ⚠️ | `research/results/E8-run03/` |
| E9-run01 | 2026-12-24/25 | aff93d7 | Training penuh 6×6, **aturan asli MiniZero**, AlphaZero 3 blok, 50 simulasi, 2.000 game + 200 langkah/iterasi (seperti paper MiniZero), 300 iterasi | ~16 jam. Akurasi policy 5% → 85% (mendatar sejak iter ~200), loss policy 3,93 → 1,02, loss value 0,86 → 0,65, panjang game 176 → 37 ply. Seri self-play ≤6%; 88% game berakhir menyerah; 62% game sampai ≤8 bidak. Adu (M/S/K): 300 vs 0 = 100/0/0, 100 vs 50 = 100/0/0, 200 vs 100 = 100/0/0, 300 vs 200 = 71/0/29, 300 vs 250 = 80/2/18. **Agen terus menguat sampai akhir.** Checkpoint K3: 50, 100, 150, 200, 300 | ✅ | `research/results/E9-run01/` |
| E11-run01 | 2026-12-25 | (lihat commit) | Harness K3 pertama: set uji 5 kelas × 300 rb sampel (1,33 jt posisi menang/kalah, nilai DB tiap langkah), network mentah checkpoint E9 (0–300), riwayat input repeat/empty | Blunder pasti (posisi menang): iter 0 = 28,6%, iter 100 = 3,6%, iter 300 = 3,8% (mendatar sejak iter 100). **H1 awal (iter 300, terstrata kelas × DTW × jumlah langkah menang):** non-lokal +1,56 ± 0,04 pp vs lokal (4,71% vs 2,95%); naik bertahap dengan jumlah loop (+2,0 / +3,9 / +7,8 pp untuk 2/3/4 loop) dan jarak (+0,3 → +2,1 pp); ladder +3,1 pp; **ladder dengan godaan +9,4 pp (blunder 21,5%)**. Arah sama dengan riwayat empty. **Catatan:** akurasi tanda value ≈ tebakan bidak terbanyak (0,923 vs 0,911) dan peka cara mengisi riwayat; blunder metrik utama | ✅ awal | `research/results/E11-run01/` |

---

## 8. Bacaan pendukung per percobaan

| Percobaan | Bacaan |
|---|---|
| E2–E3 | Thompson (1986); Romein & Bal (2003), *Solving Awari with Parallel Retrograde Analysis* |
| E3 (implementasi cepat) | Browne (2014), *Bitboard Methods for Games* |
| E5 | Schadd dkk. (2008), *Best Play in Fanorona Leads to Draw*; Allis (1994); Nagai (2002), df-pn |
| E6–E9 | Paper MiniZero; Silver dkk. (2018), AlphaZero; Danihelka dkk. (2022), Gumbel |
| E10–E12 | Haque, Wei & Müller (ACG 2021), Lc0 vs tablebase; arXiv 2609.09094 (*blunder rate*); arXiv 2301.11857 |
| E13 | Ju, Wu, Shih & Wu (IJCAI 2025), ResTNet; Lan dkk. (NeurIPS 2022) |
