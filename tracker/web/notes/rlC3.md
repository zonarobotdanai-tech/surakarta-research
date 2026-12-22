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

---

# Tambahan (22 Des 2026): rentang Q, Q vs Q*, dan DTW

## Rentang nilai Q
Di riset Anda, **Q(s,a) selalu antara −1 dan +1**, karena:
- reward hanya ada di akhir permainan: menang **+1**, seri **0**, kalah **−1**;
- γ = 1 (tanpa diskon);
- rata-rata dari angka antara −1 dan +1 pasti juga antara −1 dan +1.

Ini **bukan** aturan umum RL. Rentang Q mengikuti besar reward:
- **Atari:** skor bisa ratusan, jadi Q juga ratusan. MuZero/MiniZero untuk Atari menormalkan Q ke [0, 1] sebelum dipakai di PUCT.
- **Board game (AlphaZero):** Q ∈ [−1, +1].

Q dihitung dari sudut pandang **pemain yang jalan di s**. Bagi lawan, tandanya terbalik (prinsip negamax).

## Q* (nilai sebenarnya) vs Q (tebakan agen)

| | **Q\*(s,a): nilai sebenarnya** | **Q(s,a): tebakan agen** |
|---|---|---|
| Sumber | Database (permainan sempurna) | Rata-rata simulasi MCTS dan value head v |
| Nilai | **Hanya −1, 0, atau +1** | **Berapa saja di antara −1 dan +1** |
| Pada ≤8 bidak | Diketahui pasti | Tetap tebakan, karena agen tidak membaca database |

Cara mengambil Q\* dari database:

```
Q*(s,a) = − V*(s')     (s' = posisi setelah langkah a; tanda dibalik karena giliran berganti)
```

Contoh perbandingan (inti K3):

| Posisi | Q\* (DB) | Q agen | Penilaian |
|---|---|---|---|
| P1 | +1 | +0,92 | ✅ benar dan yakin |
| P2 | 0 | +0,15 | ✅ hampir benar |
| P3 | −1 | **+0,60** | ❌ salah besar: yakin unggul padahal kalah |

Catatan: untuk **diagnosis (K3)**, agen **tidak boleh** membaca database. Memberi agen akses database, seperti tablebase di engine catur, adalah ide untuk **RQ4** (memperbaiki agen).

## Apakah Q merata-rata?
Q(s,a) mengukur seberapa bagus memilih a di s, **diukur dari hasil akhir permainan**, bukan dari keadaan saat itu saja. Langkah-langkah sesudahnya bisa berbeda-beda, jadi Q adalah **rata-rata (expected value)** hasil akhir.

| Jenis Q | Merata-rata? | Kenapa |
|---|---|---|
| Q di MCTS agen | **Ya** | Rata-rata hasil semua simulasi lewat (s,a). Contoh: +1, +1, 0, −1 → Q = 0,25 |
| Q dari policy acak π | **Ya** | Langkah sesudahnya acak |
| Q\* dari database | **Tidak perlu** | Tanpa dadu dan dengan permainan sempurna, masa depannya hanya satu jalur pasti |

Analogi: **Q agen** = survei ke 100 orang; **Q\*** = peta yang sempurna.

## DTW (Distance To Win)
**DTW = berapa ply sampai permainan selesai jika kedua pihak bermain sempurna.**
- **1 ply = 1 giliran satu pemain.** Satu langkah Anda + satu langkah lawan = 2 ply.
- Pihak yang menang memilih jalan **tercepat**. Pihak yang kalah bertahan **selama mungkin**.
- Di database Anda, DTW termasuk tangkapan terakhir.

Contoh "MENANG dalam 3 ply":
1. Ply 1: Anda melangkah (memasang ancaman).
2. Ply 2: lawan melangkah, tapi tidak bisa lolos.
3. Ply 3: Anda menangkap bidak terakhir lawan.

Untuk pihak yang kalah dibaca "KALAH dalam n ply".

| Kelas | DTW terpanjang |
|---|---|
| 1v1 | 3 ply |
| 2v2 | 13 ply |
| 4v4 | **35 ply** (sekitar 18 langkah Anda yang semuanya harus tepat) |

Q\* hanya bilang **menang/seri/kalah**. DTW menambah **seberapa sulit**. Pertanyaan riset: **apakah agen makin sering salah ketika DTW makin besar?**

## ✍️ Untuk ditulis di buku (tambahan)

```
═══════════════════════════════════════════════
 Q LANJUTAN + DTW
═══════════════════════════════════════════════
RENTANG Q
  Riset (board game): Q ∈ [−1, +1]
    karena reward hanya di akhir (+1/0/−1), γ = 1
  Umum (Atari): Q bisa ratusan → perlu normalisasi

Q* vs Q
  Q*(s,a) = nilai sebenarnya (DB)  → hanya −1/0/+1
  Q(s,a)  = tebakan agen (MCTS)    → −1 … +1 (kontinu)
  Q*(s,a) = − V*(s')
(!) K3: bandingkan Q agen dengan Q*
    contoh salah: Q* = −1, agen = +0,60

APAKAH Q MERATA-RATA?
  Q agen  → YA  (rata-rata simulasi)
  Q*      → tidak perlu (1 jalur pasti)

DTW = Distance To Win
  = jumlah PLY sampai selesai, permainan sempurna
  1 ply = 1 giliran satu pemain
  pemenang: jalan tercepat; yang kalah: bertahan lama
  1v1: 3 ply | 2v2: 13 ply | 4v4: 35 ply
(!) Hipotesis: kesalahan agen naik bersama DTW
───────────────────────────────────────────────
UJI DIRI
  4. Kenapa Q agen bisa 0,37 padahal Q* hanya −1/0/+1?
  5. Simulasi lewat (s,a): +1, 0, +1, +1 → Q = ?
  6. "KALAH dalam 4 ply": siapa yang menangkap
     bidak terakhir, dan di ply ke berapa?
═══════════════════════════════════════════════
```

**Jawaban uji diri (tambahan):**
4. Q agen adalah rata-rata simulasi dari permainan agen sendiri yang belum sempurna, sedangkan Q\* dari permainan sempurna.
5. Q = (1 + 0 + 1 + 1) / 4 = **0,75**.
6. Lawan, di ply ke-4 (ply 1 dan 3 milik Anda, ply 2 dan 4 milik lawan).

---

# Tambahan (22 Des 2026): V vs Q vs π, jangan tertukar

**V tidak menyangkut langkah tertentu.** V menilai posisinya saja, sebelum memilih langkah.

| Simbol | Pertanyaan | Masukan |
|---|---|---|
| **V(s)** | "**Posisi ini** seberapa bagus untuk saya?" | Posisi saja |
| **Q(s, a)** | "Kalau saya **mainkan langkah a** di sini, seberapa bagus hasilnya?" | Posisi dan langkah |
| **π(a\|s)** | "Seberapa **sering** saya memilih langkah a?" (peluang) | Posisi dan langkah |

"Seberapa besar saya ambil action ini" adalah **π**, bukan V.

Contoh:

| Langkah | π(a\|s) | Q(s,a) |
|---|---|---|
| a₁ | 0,5 | +0,4 |
| a₂ | 0,3 | +0,8 |
| a₃ | 0,2 | −0,6 |

```
V(s) = 0,5·(0,4) + 0,3·(0,8) + 0,2·(−0,6) = 0,20 + 0,24 − 0,12 = 0,32
```

**Analogi persimpangan jalan:**
- **V** = seberapa bagus posisi saya **di persimpangan ini** (sebelum memilih jalan);
- **Q** = seberapa bagus kalau saya ambil **jalan kiri**;
- **π** = seberapa **sering** saya memilih jalan kiri.

**V besar vs v kecil:** V(s) = nilai secara teori; V\* = nilai pasti dengan permainan sempurna (database); **v** = tebakan value head untuk V(s).

## ✍️ Untuk ditulis di buku (tambahan)

```
═══════════════════════════════════════════════
 V vs Q vs π
═══════════════════════════════════════════════
  V(s)    = nilai POSISI        (belum pilih langkah)
  Q(s,a)  = nilai LANGKAH a dari posisi s
  π(a|s)  = PELUANG memilih langkah a
  V(s) = Σ π(a|s) · Q(s,a)

  Persimpangan: V = posisi saya di simpang
                Q = nilai jalan kiri
                π = seberapa sering pilih kiri

  V  = teori | V* = pasti (DB) | v = tebakan network
───────────────────────────────────────────────
UJI DIRI
  7. π = (0,5; 0,5), Q = (+0,8; 0) → V = ?
  8. "Seberapa sering saya pilih a" itu V, Q, atau π?
═══════════════════════════════════════════════
```

**Jawaban:** 7. V = 0,4 + 0 = **0,4**. 8. **π**.
