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
