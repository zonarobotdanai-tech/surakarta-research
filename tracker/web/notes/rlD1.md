# Rangkuman machine learning dan deep learning (untuk riset AlphaZero)

## 1. Hubungan AI, ML, DL, RL

```
AI (kecerdasan buatan)
 └─ Machine Learning: komputer belajar dari DATA, bukan dari aturan yang ditulis manual
     ├─ Supervised learning   : belajar dari contoh + kunci jawaban
     ├─ Unsupervised learning : mencari pola tanpa kunci jawaban
     └─ Reinforcement learning: belajar dari reward hasil mencoba
 Deep Learning: ML yang memakai NEURAL NETWORK berlapis banyak
               (bisa dipakai di ketiga jenis di atas)
```

**AlphaZero = RL + deep learning.** Self-play (RL) menghasilkan data, dan neural network (DL) belajar dari data itu dengan cara *supervised*: posisi s → kunci jawaban (z untuk v, π dari MCTS untuk p).

## 2. Ide dasar machine learning
Program biasa: **aturan + data → jawaban**. Machine learning: **data + jawaban → aturan** (model).

Empat bahan setiap model ML:

| Bahan | Arti | Di AlphaZero |
|---|---|---|
| **Data** | Contoh input dan kunci jawaban | Posisi dari self-play + (z, π) |
| **Model** | Fungsi dengan parameter θ yang bisa diatur | Neural network ResNet |
| **Loss** | Angka "seberapa salah" | (z − v)² − πᵀ log p + c‖θ‖² |
| **Optimizer** | Cara mengubah θ supaya loss turun | Gradient descent (SGD) |

## 3. Siklus training

```
ulangi:
  1. ambil sekumpulan data (batch)
  2. FORWARD : hitung tebakan model (v, p)
  3. hitung LOSS (bandingkan dengan z, π)
  4. BACKWARD: hitung gradien loss terhadap setiap bobot (backpropagation)
  5. UPDATE  : θ ← θ − α · gradien
```

- **Batch:** sebagian kecil data sekaligus (MiniZero: 1.024 posisi), lebih cepat dan stabil daripada satu per satu.
- **Epoch / step:** satu kali update = satu step.
- **Learning rate α:** besar langkah. Terlalu besar → loncat-loncat; terlalu kecil → lambat.

## 4. Neural network

**Neuron** = jumlah tertimbang + fungsi aktivasi:

```
y = aktivasi( w₁x₁ + w₂x₂ + … + b )
```

- w (bobot) dan b (bias) adalah parameter θ yang dipelajari.
- **Aktivasi** (misalnya ReLU: max(0, x)) membuat network bisa mempelajari pola yang tidak lurus.

**Layer** = banyak neuron berdampingan. **Deep** = banyak layer bertumpuk. Layer awal mempelajari pola sederhana, layer berikutnya menggabungkannya menjadi pola yang lebih rumit.

**Backpropagation** = aturan rantai yang diterapkan dari loss mundur ke setiap bobot, sehingga setiap bobot tahu ke mana harus bergeser.

## 5. Jenis network yang relevan

| Jenis | Ide | Di riset Anda |
|---|---|---|
| **CNN** (convolutional) | Filter kecil (misal 3×3) digeser di seluruh papan untuk mencari pola lokal | Badan network AlphaZero |
| **ResNet** | CNN dengan "jalan pintas" (skip connection) supaya network dalam tetap bisa dilatih | Arsitektur standar AlphaZero/MiniZero |
| **Transformer** | Attention: setiap petak bisa langsung "melihat" petak mana pun | **ResTNet** (H2): ResNet + Transformer untuk pola jarak jauh |

**Kaitan dengan H1/H2:** CNN melihat papan lewat filter lokal 3×3. Pola jarak jauh harus dirakit lewat banyak layer. Tangkapan loop Surakarta menghubungkan petak yang berjauhan, jadi pertanyaannya: apakah CNN mempelajarinya dengan baik, atau attention (ResTNet) lebih cocok?

## 6. Masalah umum

| Masalah | Arti | Penanganan |
|---|---|---|
| **Overfitting** | Hafal data latih, buruk di data baru | Lebih banyak data, regularisasi c‖θ‖² |
| **Underfitting** | Model terlalu sederhana | Network lebih besar, training lebih lama |
| **Generalisasi** | Kemampuan menebak benar pada posisi yang belum pernah dilihat | Inilah yang Anda ukur dengan database |
| **Distribusi data** | Model hanya bagus di jenis posisi yang sering ia lihat | Agen jarang melihat posisi tertentu → error di sana |

**Penting untuk K3:** agen hanya belajar dari posisi yang muncul di self-play-nya sendiri. Posisi endgame yang jarang muncul bisa dipelajari dengan buruk. Database Anda bisa mengukur ini langsung.

## 7. AlphaZero dalam bahasa ML

```
DATA      : posisi dari self-play (RL)
MODEL     : ResNet → policy head p, value head v
LABEL     : z (hasil permainan), π (distribusi kunjungan MCTS)
LOSS      : (z − v)² − πᵀ log p + c‖θ‖²
OPTIMIZER : SGD dengan backpropagation
SIKLUS    : self-play → training → network baru → self-play lagi
```

## ✍️ Untuk ditulis di buku

```
═══════════════════════════════════════════════
 MACHINE LEARNING & DEEP LEARNING
═══════════════════════════════════════════════
AI ⊃ ML ⊃ DL
  ML  = belajar dari data (bukan aturan manual)
        supervised | unsupervised | reinforcement
  DL  = ML dengan neural network berlapis banyak
  AlphaZero = RL (self-play) + DL (network)

PROGRAM BIASA : aturan + data  → jawaban
ML            : data + jawaban → aturan (model)

4 BAHAN
  data | model θ | loss | optimizer

SIKLUS TRAINING
  forward → loss → backward (backprop) → update
  θ ← θ − α·gradien
  batch = sekumpulan data sekaligus

NEURON
  y = aktivasi(Σ wᵢxᵢ + b),  ReLU = max(0, x)
  deep = banyak layer bertumpuk

JENIS NETWORK
  CNN        : filter lokal 3×3
  ResNet     : CNN + jalan pintas (AlphaZero)
  Transformer: attention, lihat petak mana pun
               → ResTNet (H2)

MASALAH
  overfitting | underfitting | generalisasi
(!) agen hanya belajar dari posisi self-play-nya
    → posisi jarang = error → diukur dengan DB

ALPHAZERO
  data: self-play | label: z, π
  loss: (z−v)² − πᵀlog p + c‖θ‖²
───────────────────────────────────────────────
UJI DIRI
  1. Apa beda program biasa dan ML?
  2. Sebutkan 5 langkah siklus training.
  3. Kenapa ResTNet relevan untuk tangkapan loop?
  4. Kenapa agen bisa salah di posisi endgame jarang?
═══════════════════════════════════════════════
```

**Jawaban uji diri:**
1. Program biasa: manusia menulis aturan. ML: aturan (model) dipelajari dari data + jawaban.
2. Ambil batch → forward → hitung loss → backward (gradien) → update bobot.
3. Tangkapan loop menghubungkan petak berjauhan; attention bisa langsung menghubungkan petak mana pun, sedangkan CNN harus merakitnya lewat banyak layer.
4. Network belajar dari distribusi posisi self-play; posisi yang jarang muncul hanya punya sedikit data latih.
