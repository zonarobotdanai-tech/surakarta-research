# Notasi Q(s, a) dan π_θ(a | s)

Materi untuk item RL Roadmap **Fase C: MDP, return, V^π, Q^π, persamaan Bellman**. Dibuat 22 Des 2026.

## 1. Dua simbol yang sering tertukar

| Simbol | Nama | Dibaca | Menjawab | Keluarannya |
|---|---|---|---|---|
| **π_θ(a \| s)** | *Policy* (kebijakan) | "pi theta dari a, **diberikan** s" | "Di posisi s, seberapa mungkin saya memilih langkah a?" | **Peluang**, 0 sampai 1 |
| **Q(s, a)** | *Action-value* (nilai langkah) | "Q dari s koma a" | "Kalau di posisi s saya memainkan a, seberapa bagus hasilnya?" | **Expected value**, −1 sampai +1 |

- Simbolnya **π (pi)**, bukan φ (phi). φ biasanya dipakai untuk *fitur* φ(s) atau untuk parameter network lain.
- **θ (theta)** = bobot neural network. π_θ artinya "policy yang dihitung oleh network dengan bobot θ".

## 2. Tanda "|" vs tanda koma
- **"|" berarti "diberikan" (given).** Ini notasi peluang bersyarat. Karena itu π selalu ditulis **π(a | s)**: peluang langkah a, *diberikan* posisi s. Urutannya **a dulu, baru s**.
- **Q memakai koma: Q(s, a)**, bukan Q(s | a). Q bukan peluang, melainkan fungsi dengan dua masukan (posisi dan langkah). Urutannya **s dulu, baru a**.
- Jadi "Q(s | a)" adalah penulisan yang keliru. Yang benar **Q(s, a)**.

## 3. Definisi Q
**Q^π(s, a) = expected return jika di posisi s memainkan langkah a, lalu sesudahnya mengikuti policy π.**

Contoh di Surakarta, di posisi s ada 3 langkah:

| Langkah a | π(a \| s), seberapa sering dipilih | Q(s, a), seberapa bagus |
|---|---|---|
| a₁: langkah biasa ke tengah | 0,6 | +0,2 |
| a₂: tangkapan loop jarak jauh | **0,1** | **+0,9** |
| a₃: mundur ke pojok | 0,3 | −0,4 |

Langkah terbaik adalah a₂ (Q tertinggi), tetapi policy jarang memilihnya (peluang hanya 0,1). **Inilah pola kesalahan yang dicari riset Anda:** langkah menang non-lokal yang diberi peluang kecil oleh policy.

## 4. Hubungan V, Q, dan π
- **V(s)** = nilai **posisi**, yaitu rata-rata Q dari semua langkah, ditimbang dengan peluang memilihnya:
  V^π(s) = Σₐ π(a | s) · Q^π(s, a)
- Contoh tabel di atas: V = 0,6·0,2 + 0,1·0,9 + 0,3·(−0,4) = 0,12 + 0,09 − 0,12 = **0,09**
- **Nilai optimal:** V\*(s) = maxₐ Q\*(s, a), yaitu langkah terbaik saja. Di contoh: **0,9**.
- Database Anda berisi V\* dan Q\* yang pasti. Q\*(s, a) di database adalah nilai posisi anak setelah langkah a, dilihat dari pemain yang melangkah.

## 5. Di AlphaZero / MiniZero

| Simbol di paper | Asalnya | Sama dengan |
|---|---|---|
| **p** atau **P(s, a)** (*prior*) | **Policy head** network | **π_θ(a \| s)** |
| **v** | **Value head** network | tebakan **V(s)** |
| **Q(s, a)** | **Rata-rata hasil simulasi MCTS** yang melewati langkah a | tebakan **Q(s, a)** |
| **π** (search policy) | Distribusi **jumlah kunjungan** MCTS | policy yang sudah diperbaiki oleh search |

Rumus PUCT menggabungkan keduanya:
**a = argmax [ Q(s, a) + c · P(s, a) · √ΣN / (1 + N(s, a)) ]**
- Q(s, a): seberapa bagus langkah itu sejauh ini (eksploitasi)
- P(s, a) = π_θ(a | s): seberapa direkomendasikan oleh network (eksplorasi)

Dengan contoh tabel di atas, a₂ punya P kecil (0,1), sehingga jarang dikunjungi. Selama a₂ belum dikunjungi, MiniZero memberinya Q̂ yang pesimis. Akibatnya Q(s, a₂) yang sebenarnya tinggi (+0,9) bisa tidak pernah ketahuan.

## ✍️ Untuk ditulis di buku

```
═══════════════════════════════════════════════
  NOTASI Q(s,a) DAN π_θ(a|s)            22/12/2026
═══════════════════════════════════════════════

(!) π_θ(a | s)  = POLICY
    "peluang memilih langkah a, DIBERIKAN posisi s"
    → keluaran: PELUANG (0 … 1)
    → θ = bobot network
    → "|" = "given" (peluang bersyarat)
    → urutan: a | s   (langkah | posisi)

(!) Q(s, a)     = ACTION-VALUE
    "seberapa bagus memainkan a di posisi s"
    → keluaran: EXPECTED VALUE (−1 … +1)
    → pakai KOMA, bukan "|"
    → urutan: s, a    (posisi, langkah)

    SALAH: Q(s|a)   BENAR: Q(s,a)
    SALAH: φ_θ      BENAR: π_θ  (pi, bukan phi)

───────────────────────────────────────────────
(!) HUBUNGAN
    V(s)  = Σ π(a|s) · Q(s,a)   (rata-rata tertimbang)
    V*(s) = max Q*(s,a)          (langkah terbaik)

CONTOH
    a₁: π=0,6  Q=+0,2
    a₂: π=0,1  Q=+0,9   ← terbaik tapi jarang dipilih!
    a₃: π=0,3  Q=−0,4
    V  = 0,12 + 0,09 − 0,12 = 0,09
    V* = 0,9

───────────────────────────────────────────────
DI ALPHAZERO
    P(s,a) = p   = π_θ(a|s)   ← policy head
    v            ≈ V(s)       ← value head
    Q(s,a)       = rata-rata simulasi MCTS
    π (search)   = distribusi kunjungan MCTS

    PUCT: Q(s,a) + c·P(s,a)·√ΣN/(1+N)
          eksploitasi  eksplorasi

(!) RISET: langkah menang non-lokal dengan
    P kecil → jarang dikunjungi → Q tak ketahuan

───────────────────────────────────────────────
UJI DIRI
  1. Baca keras-keras: π_θ(a|s) dan Q(s,a)
  2. Kenapa π memakai "|" tapi Q memakai koma?
  3. Hitung V jika π=(0,5; 0,5), Q=(+1; −1)
═══════════════════════════════════════════════
```

**Jawaban uji diri:**
1. "Pi theta dari a, diberikan s" dan "Q dari s, a".
2. π adalah peluang bersyarat (peluang a *diberikan* s). Q adalah fungsi nilai dengan dua masukan, bukan peluang.
3. V = 0,5·(+1) + 0,5·(−1) = **0**.
