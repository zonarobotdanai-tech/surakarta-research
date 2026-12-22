# Turunan dan gradien: dari loss ke training

## 1. Kenapa loss harus "diturunkan"
Kata "diturunkan" punya dua arti yang nyambung:
1. **dicari turunannya** (derivative);
2. **dibuat lebih kecil**.

Kita mencari **turunan** loss supaya tahu cara **menurunkan** loss.

Network punya **jutaan bobot θ**. Mencoba semua kombinasi mustahil. Turunan menjawab: **kalau bobot diubah sedikit, ke arah mana loss turun?**

| Informasi dari turunan | Arti |
|---|---|
| **Tanda** (+/−) | Arah: positif → kecilkan, negatif → besarkan |
| **Besar angka** | Seberapa jauh dari benar: besar → koreksi besar, kecil → koreksi kecil |

**Analogi:** turun gunung dengan mata tertutup. Anda tidak melihat lembahnya, tapi kaki bisa merasakan kemiringan tanah. Kemiringan itu adalah turunan. Melangkah ke arah menurun, lalu ulangi.

**Gradien** = turunan untuk banyak variabel sekaligus (satu kemiringan per bobot).

**Kenapa tidak langsung dicari jawabannya?** Untuk satu variabel bisa: 2(v − z) = 0 → v = z. Tapi untuk network dengan jutaan bobot dan jutaan data, persamaan "turunan = 0" tidak bisa dipecahkan langsung. Jadi kita melangkah sedikit demi sedikit (gradient descent).

## 2. Apa itu z
**z = hasil akhir permainan self-play yang benar-benar terjadi**: +1 / 0 / −1, dilihat dari pemain yang jalan di setiap posisi.

Contoh permainan yang dimenangkan Merah:

| Posisi | Yang jalan | z |
|---|---|---|
| s₁ | Merah | +1 |
| s₂ | Biru | −1 |
| s₃ | Merah | +1 |

| Simbol | Apa | Dari mana | Nilai |
|---|---|---|---|
| **v** | Tebakan network | Value head | −1 … +1 |
| **z** | Hasil nyata satu permainan | Self-play agen | +1 / 0 / −1 |
| **V\*** | Nilai sebenarnya | Database | +1 / 0 / −1 |

**z ≠ V\*.** Contoh: s₂ menurut database menang untuk Biru (V\* = +1), tapi Biru melewatkan tangkapan loop dan kalah, sehingga z = −1. Network dilatih dengan label yang salah. Jika berulang, v belajar nilai keliru dengan yakin: salah satu sumber value error di K3.

## 3. Latihan: turunkan f(v) = (z − v)²
Aturan:
- **pangkat:** turunan x² = 2x;
- **rantai:** turunan luar × turunan dalam. z dianggap konstanta.

```
luar : 2(z − v)
dalam: d/dv (z − v) = −1
f'(v) = 2(z − v)·(−1) = 2(v − z)
```

Cek dengan menjabarkan: z² − 2zv + v² → turunan −2z + 2v = 2(v − z). ✅

| Kasus | f'(v) | Arti |
|---|---|---|
| **v > z** (terlalu optimis), v = 0,8, z = −1 | +3,6 | **Turunkan v** |
| v < z (terlalu pesimis), v = 0,4, z = +1 | −1,2 | Naikkan v |
| v = z | 0 | Sudah minimum |

**Jawaban soal:** jika v > z, turunan positif, jadi menaikkan v menambah loss. Training **menurunkan v** ke arah z.

## 4. Gradient descent

```
v_baru = v_lama − α · f'(v)      (α = learning rate)
```

Contoh: v = 0,8, z = −1, α = 0,1 → v_baru = 0,8 − 0,1 × 3,6 = **0,44**.

Sebenarnya yang diubah adalah **bobot θ**, bukan v langsung. Aturan rantai dipakai lagi untuk meneruskan gradien dari v ke θ: inilah **backpropagation** (item D1).

## ✍️ Untuk ditulis di buku

```
═══════════════════════════════════════════════
 TURUNAN DAN GRADIEN
═══════════════════════════════════════════════
KENAPA DITURUNKAN?
  cari TURUNAN loss → tahu cara MENURUNKAN loss
  tanda  → arah (+ kecilkan, − besarkan)
  besar  → seberapa jauh dari benar
  GRADIEN = turunan untuk banyak bobot sekaligus
  Analogi: turun gunung mata tertutup
           (kaki merasakan kemiringan)

z = hasil nyata 1 permainan self-play (+1/0/−1)
    dari sudut pandang pemain yang jalan
  v  = tebakan network
  z  = kunci jawaban training
  V* = nilai sebenarnya (database)
(!) z ≠ V*  → label salah → value error

LATIHAN  f(v) = (z − v)²
  aturan rantai: luar 2(z−v) × dalam (−1)
  f'(v) = 2(v − z)
  v > z → f' > 0 → TURUNKAN v (terlalu optimis)
  v < z → f' < 0 → NAIKKAN v  (terlalu pesimis)
  v = z → f' = 0 → minimum

GRADIENT DESCENT
  θ_baru = θ_lama − α · gradien
  contoh: v=0,8 z=−1 α=0,1 → v_baru = 0,44
───────────────────────────────────────────────
UJI DIRI
  1. z = 0, v = −0,5 → f'(v) = ? naik/turun?
  2. lanjut α = 0,1 → v_baru = ?
  3. kenapa loss dikuadratkan?
  4. kenapa z bisa berbeda dari V*?
═══════════════════════════════════════════════
```

**Jawaban uji diri:**
1. f' = 2(−0,5 − 0) = **−1,0**, negatif → **v naik**.
2. v_baru = −0,5 − 0,1 × (−1,0) = **−0,4**.
3. Supaya loss selalu ≥ 0, minimum tepat di v = z, dan kesalahan besar dikoreksi lebih kuat.
4. z berasal dari satu permainan agen yang belum sempurna; V\* dari permainan sempurna.
