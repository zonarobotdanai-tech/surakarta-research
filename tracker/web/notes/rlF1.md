# Value head v: "intuisi" agen AlphaZero

## 1. Di mana letaknya
Jaringan AlphaZero punya **satu badan** yang bercabang menjadi **dua kepala (head)**:

```
posisi papan (s)
      │
      ▼
 ┌──────────────┐
 │    BADAN     │  lapisan konvolusi / ResNet
 │ (body/trunk) │  mengubah papan menjadi "fitur"
 └──────┬───────┘
        ├──────────────► POLICY HEAD → p  (peluang tiap langkah)
        └──────────────► VALUE HEAD  → v  (satu angka, −1 … +1)
```

| Kepala | Keluaran | Pertanyaan yang dijawab |
|---|---|---|
| Policy head | p, satu peluang untuk setiap langkah | "Langkah mana yang kemungkinan bagus?" |
| **Value head** | **v, satu angka antara −1 dan +1** | **"Seberapa bagus posisi ini untuk pemain yang jalan?"** |

Kedua kepala memakai badan yang sama, jadi fitur yang dipelajari untuk satu kepala membantu kepala lainnya.

## 2. Apa yang ditebak v
**v adalah tebakan untuk V(s)**: expected value hasil akhir permainan dari posisi s, dilihat dari pemain yang jalan.

| v | Arti |
|---|---|
| +0,9 | Agen yakin menang |
| ≈ 0 | Seimbang, kemungkinan seri, atau agen tidak yakin |
| −0,8 | Agen yakin kalah |

Keluarannya selalu di antara −1 dan +1 karena lapisan terakhirnya memakai fungsi **tanh**, yang "memeras" angka berapa pun ke rentang itu.

**Bedanya dengan Q:**
- **v (≈ V)**: **satu angka per posisi**. "Posisi ini sebagus apa?"
- **Q(s,a)**: **satu angka per langkah**. "Langkah a dari posisi ini sebagus apa?"
- Hubungannya: V(s) = Σ π(a|s) · Q(s,a).

## 3. Bagaimana v belajar
Dari permainan self-play:
1. Agen bermain melawan dirinya sendiri sampai selesai.
2. Hasil akhirnya **z** = +1, 0 atau −1, dilihat dari pemain yang jalan di setiap posisi s dalam permainan itu.
3. Network dilatih supaya v(s) mendekati z, dengan bagian loss:

```
(z − v)²      ← kuadrat selisih (mean squared error)
```

Jika posisi yang mirip menghasilkan z = +1, +1, 0, −1 di berbagai permainan, nilai v yang membuat loss **paling kecil** adalah rata-ratanya, yaitu 0,25. Jadi **v belajar "average" z dari jutaan permainan**, dan average itu mendekati expected value (hukum bilangan besar).

Loss lengkap AlphaZero:

```
L = (z − v)²  −  πᵀ log p  +  c‖θ‖²
    value       policy       regularisasi
```

## 4. Bagaimana v dipakai di MCTS
**v menggantikan rollout.** Ketika MCTS mencapai daun (posisi baru):
- **Dulu (rollout):** mainkan permainan acak sampai selesai, lalu pakai hasilnya.
- **AlphaZero:** tanyakan ke network, lalu pakai **v** langsung.

Nilai v itu lalu di-**backup** ke atas pohon, dengan tanda dibalik setiap naik satu tingkat karena giliran berganti. Q(s,a) di setiap simpul adalah **rata-rata v** dari semua daun di bawah langkah a.

Artinya: **jika v salah secara sistematis, Q juga ikut salah**, karena Q dibangun dari v.

## 5. Kenapa v bisa salah
1. **Belajar dari permainan sendiri yang belum sempurna.** Target z berasal dari self-play agen. Jika agen sering gagal melihat suatu taktik, hasil z ikut "salah", dan v mempelajari versi agen tentang nilai posisi, bukan V\*.
2. **Generalisasi dari posisi yang terlihat mirip.** Network tidak menghafal setiap posisi. Ia menebak dari pola. Dua posisi bisa terlihat mirip tetapi berbeda nilai, misalnya karena satu bidak membuka jalur tangkapan loop dari jauh.
3. **Kesalahan sistematis, bukan acak.** Untuk posisi yang sama, v selalu memberi jawaban salah yang sama. Mengulang tidak membantu. Search (MCTS) bisa memperbaikinya, tetapi hanya jika langkah yang benar cukup sering dikunjungi.

## 6. Hubungan dengan riset Anda
Database memberi **V\*** untuk setiap posisi ≤8 bidak: +1, 0 atau −1.

| Posisi | V\* (DB) | v agen | Penilaian |
|---|---|---|---|
| P1 | +1 | +0,88 | ✅ benar |
| P2 | 0 | −0,10 | ✅ hampir benar |
| P3 | −1 | **+0,70** | ❌ **value error**: yakin unggul padahal kalah |

Di K3 Anda mengukur:
- **value error**: tanda v berbeda dari V\*, atau selisihnya besar;
- di **posisi tipe apa** error terjadi (non-local vs lokal, H1);
- apakah error **naik bersama DTW**;
- apakah **search** memperbaiki error itu atau tidak.

## ✍️ Untuk ditulis di buku

```
═══════════════════════════════════════════════
 VALUE HEAD v
═══════════════════════════════════════════════
STRUKTUR
  papan s → BADAN (ResNet) ─┬→ POLICY HEAD → p
                            └→ VALUE HEAD  → v

APA ITU v
  v ≈ V(s) = expected value hasil akhir
             dari sudut pandang pemain yang jalan
  rentang −1 … +1  (lapisan akhir: tanh)
  +1 yakin menang | 0 seimbang/seri | −1 yakin kalah

v vs Q
  v      → 1 angka per POSISI
  Q(s,a) → 1 angka per LANGKAH
  V(s) = Σ π(a|s)·Q(s,a)

BELAJAR
  target z = hasil akhir self-play (+1/0/−1)
  loss (z − v)²  → v = rata-rata z
  L = (z−v)² − πᵀlog p + c‖θ‖²

DI MCTS
  v menggantikan ROLLOUT di daun
  v di-backup ke atas (tanda dibalik tiap tingkat)
  Q = rata-rata v di bawah langkah a
(!) v salah sistematis → Q ikut salah

KENAPA SALAH
  1. z dari permainan agen sendiri (belum sempurna)
  2. menebak dari pola yang mirip
  3. salahnya konsisten, bukan acak

RISET (K3)
  bandingkan v dengan V* dari database
  contoh: V* = −1, v = +0,70 → VALUE ERROR
  tanya: tipe posisi? DTW? search memperbaiki?
───────────────────────────────────────────────
UJI DIRI
  1. Apa beda v dan Q(s,a)?
  2. Kenapa v tidak pernah bernilai 1,5?
  3. z untuk posisi mirip: +1, −1, −1, +1 → v ideal = ?
  4. Kenapa value error membuat MCTS ikut salah?
═══════════════════════════════════════════════
```

**Jawaban uji diri:**
1. v menilai **posisi** (satu angka), Q menilai **langkah** dari posisi itu (satu angka per langkah).
2. Lapisan terakhir value head memakai tanh, yang selalu menghasilkan angka antara −1 dan +1.
3. Rata-rata = (1 − 1 − 1 + 1) / 4 = **0**.
4. Q di MCTS adalah rata-rata nilai v di daun, jadi jika v keliru secara konsisten, rata-ratanya juga keliru.
