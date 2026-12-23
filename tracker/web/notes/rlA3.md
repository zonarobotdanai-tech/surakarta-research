# Vektor dan notasi πᵀ log p

## 1. Apa itu vektor
**Vektor = daftar angka yang berurutan.** Urutannya penting: angka ke-1 selalu berarti hal yang sama.

```
p = (0,6 ; 0,3 ; 0,1)      ← vektor dengan 3 komponen
     p₁    p₂    p₃
```

Di AlphaZero, vektor dipakai untuk **"satu angka untuk setiap langkah"**:

| Vektor | Isi | Dari mana |
|---|---|---|
| **p** | Peluang tiap langkah menurut network | Policy head |
| **π** | Peluang tiap langkah menurut MCTS (dari jumlah kunjungan) | Search |

Di Surakarta MiniZero, panjang vektor ini **1.296** = 36 petak asal × 36 petak tujuan. Langkah ilegal bernilai 0.

**Syarat vektor peluang:** semua komponen ≥ 0 dan jumlahnya **1**.

## 2. Transpose (ᵀ)
Vektor bisa ditulis **tegak (kolom)** atau **mendatar (baris)**. Tanda **ᵀ** (transpose) mengubah kolom menjadi baris.

```
     ┌ 0,7 ┐
π =  │ 0,2 │        πᵀ = ( 0,7  0,2  0,1 )
     └ 0,1 ┘
```

Dalam praktik, **πᵀ x** hanyalah cara menulis **perkalian titik (dot product)**.

## 3. Perkalian titik (dot product)
Kalikan komponen yang **sama posisinya**, lalu **jumlahkan semuanya**. Hasilnya **satu angka**.

```
πᵀ x = π₁x₁ + π₂x₂ + … + πₙxₙ = Σ πᵢ xᵢ
```

Contoh: π = (0,7 ; 0,2 ; 0,1), x = (2 ; 5 ; 10)
πᵀ x = 0,7·2 + 0,2·5 + 0,1·10 = 1,4 + 1 + 1 = **3,4**

**Ini sama dengan expected value!** Kalau π adalah peluang, πᵀ x = rata-rata x ditimbang dengan peluangnya. Contohnya V(s) = Σ π(a|s)·Q(s,a) = πᵀ Q.

## 4. log p
**log p** = ambil logaritma (natural, ln) dari **setiap komponen** p.

```
p     = ( 0,8   ; 0,2   )
log p = ( −0,22 ; −1,61 )
```

Sifat penting: peluang di antara 0 dan 1 → log-nya **negatif**.
- p dekat 1 → log p dekat 0 (hampir tidak "dihukum")
- p dekat 0 → log p sangat negatif (dihukum besar)

## 5. −πᵀ log p (cross-entropy)
Gabungan ketiganya adalah **bagian policy dari loss AlphaZero**:

```
L = (z − v)²  −  πᵀ log p  +  c‖θ‖²
                 ↑ cross-entropy
```

**Artinya:** seberapa jauh tebakan network **p** dari target MCTS **π**.
- p mirip π → nilainya **kecil** (bagus)
- p beda dari π → nilainya **besar** (network dikoreksi)

Tanda minus di depan membuat hasilnya positif (karena log p negatif).

**Kenapa π, bukan langkah terbaik saja?** MCTS sudah "berpikir lebih lama" daripada network. Jadi network dilatih **meniru hasil pemikiran MCTS**, dan lama-lama intuisinya (p) makin baik.

## 6. Latihan (soal di roadmap)
π = (1 ; 0): MCTS yakin langkah 1 yang terbaik.

**a. p = (0,8 ; 0,2)**

```
−πᵀ log p = −(1·ln 0,8 + 0·ln 0,2) = −ln 0,8 = 0,223
```

**b. p = (0,2 ; 0,8)**

```
−πᵀ log p = −(1·ln 0,2 + 0·ln 0,8) = −ln 0,2 = 1,609
```

**Jawaban:** (a) lebih kecil. Network di (a) setuju dengan MCTS, sedangkan di (b) network memberi peluang terbesar pada langkah yang salah, sehingga loss-nya lebih dari 7 kali lebih besar.

Perhatikan: karena π₂ = 0, nilai p₂ **tidak ikut dihitung**. Hanya peluang yang diberikan pada langkah yang dipilih MCTS yang menentukan loss.

## 7. Kaitan dengan riset Anda
Bayangkan posisi **ladder**: langkah menang satu-satunya adalah langkah biasa yang menyiapkan tangkapan jauh.
- Kalau network memberi p kecil (misalnya 0,01) pada langkah itu, MCTS jarang mengunjunginya (rumus PUCT memakai P = p).
- Akibatnya π dari MCTS juga kecil di langkah itu, dan network dilatih meniru π yang keliru.
- Ini bisa menjadi **lingkaran**: network tidak melihat langkah itu, sehingga MCTS tidak menemukannya, sehingga network tidak pernah belajar.

Hipotesis H1 sebagian bersandar pada mekanisme ini, dan database bisa mengukurnya: berapa p yang diberikan agen pada langkah menang di posisi ladder?

## ✍️ Untuk ditulis di buku

```
═══════════════════════════════════════════════
 VEKTOR DAN πᵀ log p
═══════════════════════════════════════════════
VEKTOR = daftar angka berurutan
  p = (p₁ ; p₂ ; … ; pₙ)
  AlphaZero: 1 angka per langkah
    p = peluang menurut NETWORK (policy head)
    π = peluang menurut MCTS (kunjungan)
  Surakarta MiniZero: n = 36 × 36 = 1.296
  vektor peluang: semua ≥ 0, jumlah = 1

TRANSPOSE ᵀ : kolom ↔ baris
DOT PRODUCT : πᵀx = Σ πᵢ xᵢ  → 1 angka
  = EXPECTED VALUE kalau π peluang
  V(s) = πᵀ Q

log p (per komponen)
  p ≈ 1 → log p ≈ 0
  p ≈ 0 → log p sangat negatif

CROSS-ENTROPY  −πᵀ log p
  = seberapa jauh p dari π
  kecil = network setuju dengan MCTS
  LOSS: L = (z−v)² − πᵀlog p + c‖θ‖²

LATIHAN  π = (1 ; 0)
  p = (0,8 ; 0,2) → −ln 0,8 = 0,223  ✓ kecil
  p = (0,2 ; 0,8) → −ln 0,2 = 1,609
(!) πᵢ = 0 → pᵢ tidak ikut dihitung

RISET
  ladder: p kecil di langkah menang
  → MCTS jarang kunjungi → π kecil
  → network meniru π → LINGKARAN
───────────────────────────────────────────────
UJI DIRI
  1. (1 ; 2 ; 3)ᵀ(4 ; 0 ; 1) = ?
  2. π = (0,5 ; 0,5), p = (0,5 ; 0,5) → −πᵀlog p = ?
  3. π = (0,5 ; 0,5), p = (0,9 ; 0,1) → −πᵀlog p = ?
  4. Kenapa ada tanda minus di depan πᵀ log p?
═══════════════════════════════════════════════
```

**Jawaban uji diri:**
1. 1·4 + 2·0 + 3·1 = **7**.
2. −(0,5·ln 0,5 + 0,5·ln 0,5) = −ln 0,5 = **0,693** (nilai terkecil yang mungkin untuk π ini).
3. −(0,5·ln 0,9 + 0,5·ln 0,1) = −(0,5·(−0,105) + 0,5·(−2,303)) = **1,204**. Lebih besar, karena p berbeda dari π.
4. log dari peluang selalu ≤ 0, jadi tanpa minus hasilnya negatif. Tanda minus membuat loss positif: makin besar, makin salah.

---

# Tambahan (23 Des 2026): pertanyaan lanjutan

## A. θ (bobot) vs p (tebakan)

| | **θ (bobot)** | **p (tebakan)** |
|---|---|---|
| Apa | Jutaan angka **di dalam** network | **Keluaran** network untuk **satu posisi** |
| Ukuran | Jutaan parameter | 1.296 angka (satu per langkah) |
| Berubah kapan | Saat **training** (optimizer) | Setiap posisi berbeda; ikut berubah kalau θ berubah |

```
posisi s ──► [ network dengan bobot θ ] ──► p = (0,6 ; 0,3 ; 0,1 ; …)
```

Analogi: **θ = otak**, **p = jawaban** otak itu untuk satu soal (posisi).
- Bobot awal (`weight_iter_0`) **acak**.
- Self-play hanya **memakai** network; bobot diperbarui di tahap **training**.

## B. Kapan bobot baru dipakai?
**Setiap iterasi**, bukan setiap game. Di MiniZero (seperti E8):

```
iterasi k:
  1. SELF-PLAY : 2.000 game, SEMUA memakai bobot yang sama
                 (hasil akhir iterasi k−1)
  2. TRAINING  : optimizer 500 langkah memakai data replay buffer
                 → bobot BARU (disimpan sebagai checkpoint)
iterasi k+1:
  1. SELF-PLAY : 2.000 game dengan bobot baru itu
  ...
```

Selama satu iterasi, bobot **tetap**. Contoh E8: `weight_iter_3500.pt` = bobot setelah iterasi 7 (7 × 500 langkah), dipakai untuk semua game iterasi 8.

## C. Setiap angka di p mewakili apa?
**Satu angka = peluang satu langkah, di posisi yang sedang dilihat.** Bukan peluang di matriks lain.

Di Surakarta MiniZero, langkah dikodekan sebagai **(petak asal, petak tujuan)**:

```
indeks = asal × 36 + tujuan        (asal, tujuan = 0 … 35)
p[indeks] = peluang network memilih langkah "asal → tujuan" di posisi s
```

Contoh: langkah dari petak 30 ke petak 24 → indeks 30·36 + 24 = 1.104, jadi p[1.104] = peluang langkah itu.

Langkah yang ilegal di posisi itu diabaikan (search hanya mempertimbangkan langkah legal), sehingga yang berarti hanya peluang langkah legal.

## D. π dari MCTS vs p dari network: kapan dipakai?
Konsepnya sama: **peluang memilih langkah a di posisi s**. Bedanya siapa yang menghasilkan:

| Simbol | Dari | Sifat |
|---|---|---|
| **p** = π_θ(a\|s) | **Network**, sekali hitung | Intuisi cepat |
| **π** (di loss) | **MCTS**, dari **jumlah kunjungan** tiap langkah setelah ratusan simulasi | Hasil berpikir, lebih baik |

**Alurnya dalam satu langkah self-play:**

```
1. Network memberi p dan v untuk posisi s
2. MCTS memakai p sebagai PRIOR (P di rumus PUCT) dan v untuk menilai daun
3. Setelah N simulasi: π = jumlah kunjungan tiap langkah / total
4. Langkah dimainkan berdasarkan π
5. π DISIMPAN sebagai target training
```

**Saat training:** loss membandingkan **p** (tebakan network sekarang) dengan **π** yang disimpan, lewat −πᵀ log p.

**Di riset Anda (K3):**
- "network mentah" = langkah dengan p terbesar, **tanpa** MCTS;
- "dengan search" = langkah dari π setelah MCTS 16 / 64 / 256 / 800 simulasi.

## E. Transpose bisa mengubah hasil
Transpose menukar baris dan kolom. Posisinya menentukan **jenis perkalian**:

```
π, x = kolom (3×1)

πᵀ x = (1×3)(3×1) = 1×1  → SATU ANGKA   (dot product)
π xᵀ = (3×1)(1×3) = 3×3  → MATRIKS 3×3  (outer product)
π x                      → TIDAK BISA dikalikan
```

Sifat: untuk vektor **πᵀx = xᵀπ**. Untuk matriks umum **AB ≠ BA** dan **(AB)ᵀ = BᵀAᵀ**.

## F. log p tidak membuat p menjadi peluang atau satu angka

```
1. p sudah PELUANG sejak keluar dari network (lapisan terakhir = SOFTMAX)
      p        = ( 0,8   ; 0,2   )
2. log p = log SETIAP komponen → masih VEKTOR
      log p    = ( −0,22 ; −1,61 )
3. πᵀ log p = dot product → SATU ANGKA
      πᵀ log p = 1·(−0,22) + 0·(−1,61) = −0,22
```

- **Softmax** membuat p menjadi peluang.
- **Dot product dengan π** membuat hasilnya satu angka.
- **log** hanya mengubah skala supaya keyakinan yang salah dihukum keras.

## G. ln p (logaritma natural)
**ln p = x artinya eˣ = p**, dengan e ≈ 2,71828. Sama seperti ¹⁰log p = 2 artinya 10² = p, hanya basisnya e.

| p | 1 | 0,8 | 0,5 | 0,2 | 0,1 | 0,01 | → 0 |
|---|---|---|---|---|---|---|---|
| ln p | 0 | −0,223 | −0,693 | −1,609 | −2,303 | −4,605 | → −∞ |

Cara menghitung: tombol **ln** di kalkulator; atau ln p = 2,3026 × ¹⁰log p; atau Python `math.log(p)`.

**Kenapa dipakai:**
1. **Menghukum keyakinan salah dengan keras:** −ln 0,9 = 0,105, tapi −ln 0,01 = 4,605.
2. **Perkalian jadi penjumlahan:** ln(a·b·c) = ln a + ln b + ln c.
3. **Turunan sederhana:** turunan ln x = 1/x; digabung softmax, gradiennya **p − π**.
4. **Makna:** −ln p = "rasa terkejut" kalau langkah itu ternyata yang benar.

## H. Cross-entropy
**Ukuran seberapa berbeda dua distribusi peluang:**

```
H(π, p) = −Σ πᵢ · ln pᵢ = −πᵀ log p
   π = target (MCTS),  p = tebakan (network)
```

Paling kecil kalau **p = π**. Contoh π = (0,5 ; 0,5):

| p | H(π, p) |
|---|---|
| (0,5 ; 0,5) | **0,693** (terkecil) |
| (0,9 ; 0,1) | 1,204 |

Intuisi: rata-rata "rasa terkejut" network kalau kenyataan mengikuti π tapi network menebak p. Training mengecilkannya.

## I. Pengingat
**"Network setuju dengan MCTS"** akan dibahas lagi di materi MCTS (Fase D: MCTS). Gambaran singkat: network = intuisi cepat, MCTS = berpikir lama; *setuju* = intuisi cepat menunjuk langkah yang sama dengan hasil berpikir lama.

## ✍️ Untuk ditulis di buku (tambahan)

```
═══════════════════════════════════════════════
 LANJUTAN: θ, p, π, TRANSPOSE, ln, CROSS-ENTROPY
═══════════════════════════════════════════════
θ = bobot (otak, jutaan angka, berubah saat TRAINING)
p = keluaran network untuk 1 posisi (jawaban)
  bobot awal acak; self-play hanya MEMAKAI network

BOBOT BARU DIPAKAI: setiap ITERASI
  self-play 2.000 game (bobot sama) → training
  → bobot baru → iterasi berikutnya

p[asal×36 + tujuan] = peluang langkah asal→tujuan
                      di posisi s

p  = policy NETWORK (cepat)
π  = policy MCTS (kunjungan/total, lebih baik)
  self-play: p → prior MCTS → π → main → simpan π
  training : loss bandingkan p dengan π

TRANSPOSE: posisi ᵀ menentukan perkalian
  πᵀx = angka | πxᵀ = matriks | πx = tidak bisa

p peluang karena SOFTMAX
log p masih vektor; πᵀ log p → 1 angka

ln p = x ⟺ eˣ = p   (e ≈ 2,718)
  ln 1 = 0 | ln 0,5 = −0,693 | ln 0,01 = −4,605
  ln p = 2,3026 × ¹⁰log p

CROSS-ENTROPY  H(π,p) = −Σ πᵢ ln pᵢ
  terkecil saat p = π
───────────────────────────────────────────────
UJI DIRI
  5. Bobot iterasi berapa dipakai di self-play
     iterasi 10?
  6. Indeks p untuk langkah petak 7 → petak 13?
  7. Apa yang membuat p menjadi peluang?
  8. ln 0,1 = ? (pakai ¹⁰log 0,1 = −1)
═══════════════════════════════════════════════
```

**Jawaban uji diri (tambahan):**
5. Bobot hasil akhir iterasi 9.
6. 7 × 36 + 13 = **265**.
7. Softmax di lapisan terakhir policy head (semua ≥ 0, jumlah 1).
8. 2,3026 × (−1) = **−2,303**.

---

# Tambahan (24 Des 2026): langkah ilegal dan entropi

## J. Indeks langkah ilegal: apakah p-nya 0?
Dari 1.296 indeks, di satu posisi hanya belasan sampai puluhan yang **legal** (16 di posisi awal). Sisanya ilegal: petak asal bukan bidak sendiri, tujuan tidak terjangkau, atau asal = tujuan.

- **p dari network tidak pernah tepat 0.** Softmax pᵢ = e^(zᵢ) / Σ e^(zⱼ), dan e pangkat apa pun selalu positif. Langkah ilegal hanya diberi peluang **sangat kecil** (misalnya 0,00001).
- **π dari MCTS tepat 0** di langkah ilegal, karena MCTS tidak pernah mengunjunginya.
- **MiniZero membuang langkah ilegal saat search.** Di `zero_actor.cpp`, hanya langkah yang lolos `isLegalAction` yang dijadikan cabang. Prior langkah legal dipakai apa adanya (tidak dinormalkan ulang).
- **Saat training:** πᵢ = 0 sehingga πᵢ · ln pᵢ = 0, jadi langkah ilegal tidak menyumbang loss langsung. Tapi karena total p = 1, menaikkan p langkah yang benar otomatis menurunkan p langkah ilegal.
- **Untuk K3:** "langkah teratas network mentah" = p terbesar **di antara langkah legal saja**.

```
             langkah legal         langkah ilegal
p (network)  0,31  0,22  0,08 …    0,0001  0,00003 …   ← kecil tapi > 0
π (MCTS)     0,40  0,25  0,10 …    0       0       …   ← tepat 0
```

## K. Entropi: contoh cuaca (video Aurélien Géron, menit ±3:49)

**Ide dasar: 1 bit = informasi yang memotong ketidakpastian menjadi separuh.**

| Kemungkinan yang sama besar | Ketidakpastian dibagi | Bit |
|---|---|---|
| 2 (cerah/hujan, 50:50) | 2 | log₂2 = 1 |
| 4 | 4 | log₂4 = 2 |
| 8 | 8 | log₂8 = 3 |

**Kalau peluangnya tidak sama** (cerah 75%, hujan 25%), lihat setiap pesan sendiri-sendiri:
- Pesan "**hujan**" (p = 0,25): kejadian ini "1 dari 4", jadi pesan itu memotong ketidakpastian **4 kali**. Informasinya **log₂(1/0,25) = log₂4 = 2 bit**.
- Pesan "**cerah**" (p = 0,75): kejadian ini sudah diduga, hanya memotong **1/0,75 = 4/3 kali**. Informasinya **log₂(4/3) ≈ 0,415 bit**.

**Aturan umumnya: informasi sebuah kejadian = log₂(1/p) = −log₂ p.** Makin jarang kejadiannya, makin besar informasinya ("rasa terkejut").

**Entropi = rata-rata informasi** (expected value!) dari semua pesan, ditimbang dengan seberapa sering pesan itu muncul:

```
H = 0,75 × 0,415  +  0,25 × 2
  = 0,311 + 0,5  ≈ 0,81 bit

Rumus umum:  H(p) = Σ pᵢ · log₂(1/pᵢ) = −Σ pᵢ · log₂ pᵢ
```

Jadi rata-rata cukup **0,81 bit**, bukan 1 bit, karena cuaca mudah ditebak (lebih sering cerah).

**Hubungan ke cross-entropy:** entropi = "kenyataan π, dan kode Anda juga dibuat dari π". Cross-entropy = "kenyataan π, tapi kode dibuat dari tebakan p": H(π, p) = −Σ πᵢ log pᵢ. Kalau p ≠ π, rata-ratanya lebih besar dari entropi. Selisihnya disebut **KL-divergence** (bagian akhir video).

Di AlphaZero dipakai **ln** (basis e), bukan log₂. Satuannya "nat", bukan bit. Bentuk rumusnya sama.

## ✍️ Untuk ditulis di buku (24 Des)

```
LANGKAH ILEGAL
  p (network): tidak pernah 0 (softmax selalu > 0), hanya sangat kecil
  π (MCTS)   : tepat 0 (tidak pernah dikunjungi)
  MiniZero membuang langkah ilegal saat search
  K3: ambil argmax p HANYA di antara langkah legal

ENTROPI
  1 bit = memotong ketidakpastian jadi separuh
  informasi kejadian = log₂(1/p) = −log₂ p
     hujan p=0,25 → log₂4     = 2 bit
     cerah p=0,75 → log₂(4/3) ≈ 0,415 bit
  entropi = RATA-RATA informasi
     H = −Σ pᵢ log₂ pᵢ = 0,75·0,415 + 0,25·2 ≈ 0,81 bit
  cross-entropy H(π,p) = −Σ πᵢ log pᵢ  ≥  H(π)
  selisihnya = KL-divergence
```

**Uji diri**
1. Peluang cerah 50%, hujan 50%. Berapa entropinya?
2. Peluang hujan 1/8. Berapa bit informasi pesan "hujan"?
3. Kenapa p untuk langkah ilegal tidak pernah tepat 0?

**Jawaban:** 1. 0,5·1 + 0,5·1 = **1 bit**. 2. log₂8 = **3 bit**. 3. Softmax memakai e^z, yang selalu positif.

## L. Entropi dan cross-entropy: definisi (24 Des)

**Gambaran 4 kotak** (cerah 75%, hujan 25%): `[cerah] [cerah] [cerah] [hujan]`
- Pesan "hujan": 4 kemungkinan menjadi 1, ketidakpastian **dibagi 4** → log₂4 = **2 bit** (2 pertanyaan ya/tidak).
- Pesan "cerah": 4 kemungkinan menjadi 3, **dibagi 4/3** → log₂(4/3) ≈ **0,415 bit**.
- **Kebalikan peluang** 1/p = "kejadian ini setara 1 dari berapa kotak yang sama besar?"
- **0,75 dipakai dua kali, tapi untuk dua tugas:** di dalam log (isi pesan) dan sebagai pengali (seberapa sering pesan datang). Cek 4 hari: 3 × 0,415 + 1 × 2 = 3,245 bit, dibagi 4 hari ≈ **0,81 bit per hari**.

**Entropi** = rata-rata rasa terkejut kalau peluangnya diketahui dengan benar = **seberapa tidak pasti kenyataan itu**.

```
H(π) = −Σ πᵢ log πᵢ
cerah 100%      → 0      (pasti)
cerah 75/25     → 0,81 bit
cerah 50/50     → 1 bit  (paling tidak pasti)
```

**Cross-entropy** = rata-rata rasa terkejut kalau kenyataan mengikuti π tapi Anda menebak dengan p = **seberapa buruk tebakan p untuk kenyataan π**.

```
H(π, p) = −Σ πᵢ log pᵢ        (kenyataan: cerah 75%, hujan 25%)
p = 75/25  → 0,81 bit   (= entropi, tebakan sempurna, nilai terkecil)
p = 50/50  → 1,00 bit
p = 99/1   → 1,67 bit   (hujan jadi sangat mengejutkan)
```

- **KL-divergence** = cross-entropy − entropi = "harga tambahan" karena tebakan salah.
- **Di AlphaZero:** π (MCTS) = kenyataan, p (network) = tebakan. Loss policy = H(π, p) = −πᵀ log p. Entropi π juga menunjukkan seberapa yakin search (≈ 0 = semua kunjungan di satu langkah).

**Yang cukup dikuasai untuk riset ini:** cross-entropy mengecil kalau p mirip π, paling kecil saat p = π, dan itulah loss policy. Penurunan rumus lebih dalam tidak wajib.

### ✍️ Untuk ditulis di buku
```
ENTROPI        H(π)   = −Σ πᵢ log πᵢ   → ketidakpastian KENYATAAN
CROSS-ENTROPY  H(π,p) = −Σ πᵢ log pᵢ   → buruknya TEBAKAN p
  H(π,p) ≥ H(π), sama jika p = π
  KL = H(π,p) − H(π)
AlphaZero: loss policy = H(π,p), π = MCTS, p = network
```
