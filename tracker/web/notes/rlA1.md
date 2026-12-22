# Expected Value (Nilai Harapan)

Materi untuk item RL Roadmap **Fase A: Peluang dan nilai harapan E[X]**. Dibuat 22 Des 2026.

## 1. Definisi
- **Expected value E[X]** adalah rata-rata nilai yang didapat jika situasi yang sama diulang tak terhingga kali.
- **Rumus:** E[X] = Σ (nilai × peluangnya) = x₁·P(x₁) + x₂·P(x₂) + … + xₙ·P(xₙ)
- **Contoh:** menang 70% (+1), seri 20% (0), kalah 10% (−1)
  E = (+1)(0,7) + (0)(0,2) + (−1)(0,1) = **0,6**
  Cara lain: 100 game memberi total 70 − 10 = 60, lalu 60 / 100 = 0,6.
- **Arti 0,6:** posisinya cukup bagus, tetapi belum pasti menang. Pasti menang = +1.

## 2. Expected value vs average (rata-rata)

| | Average | Expected value |
|---|---|---|
| Dihitung dari | **Data** yang sudah terjadi | **Peluang** (teori) |
| Rumus | (x₁ + … + xₙ) / n | Σ nilai × peluang |
| Sifat | Berubah tiap kali ambil data baru | Satu angka tetap |
| Contoh dadu | 10 lemparan: 3,8 atau 3,2 | (1+2+3+4+5+6)/6 = 3,5 |

- **Hukum bilangan besar:** makin banyak data, average makin mendekati expected value.
- Jadi **average adalah tebakan untuk expected value**.

## 3. Expected value ≠ peluang
- **Peluang** menjawab seberapa mungkin *satu* kejadian terjadi, selalu bernilai 0 sampai 1.
- **Expected value** menjawab berapa rata-rata *nilai* yang didapat, dan bisa berapa saja.
- Peluang adalah **bahan**. Expected value adalah **hasil racikannya**: setiap peluang dikalikan nilainya, lalu dijumlahkan.

Contoh dengan peluang menang yang sama-sama 50%:

| Posisi | Menang | Seri | Kalah | E[hasil] |
|---|---|---|---|---|
| A | 50% | 50% | 0% | **+0,5** |
| B | 50% | 0% | 50% | **0** |

Posisi A lebih baik, karena kalau tidak menang hasilnya seri, bukan kalah. Peluang menang saja tidak cukup untuk menilai posisi.

**Kasus khusus:** jika menang = 1 dan kalah = 0 tanpa seri, maka E = P(menang). Karena itu paper AlphaGo Zero menyebut v sebagai *probability of winning* (Go tidak punya seri). MiniZero memakai skala −1 sampai +1, dan Surakarta punya seri, sehingga **v adalah expected value, bukan peluang**.

## 4. Hubungan dengan riset
- **Q(s,a) di MCTS = average** hasil simulasi. Q adalah tebakan untuk expected value, dan makin banyak simulasi makin akurat.
- **Value head v** dilatih dengan loss (z − v)². Nilai v yang meminimalkan loss itu adalah rata-rata z, sehingga v mendekati expected value.
- **Database = nilai pasti** dengan permainan sempurna (+1 / 0 / −1). Database bukan average dan bukan peluang.
- **Inti riset:** v dan Q adalah rata-rata dari permainan agen sendiri, yang belum sempurna. Jika agen sering buta terhadap tangkapan loop jarak jauh, rata-ratanya ikut salah. Akibatnya v bisa tampak yakin dan stabil, tetapi tetap berbeda dari nilai pasti di database.
- **Contoh value error:** database = kalah (−1), sedangkan agen memberi v = +0,6.

## ✍️ Untuk ditulis di buku
Bagian bertanda **(!)** harus dihafal.

```
═══════════════════════════════════════════════
  EXPECTED VALUE (NILAI HARAPAN)        22/12/2026
═══════════════════════════════════════════════

(!) DEFINISI
    E[X] = rata-rata nilai jika situasi diulang
           tak terhingga kali

(!) RUMUS
    E[X] = Σ  nilai × peluang
         = x₁·P(x₁) + x₂·P(x₂) + ... + xₙ·P(xₙ)

CONTOH
    Menang 70% (+1) | Seri 20% (0) | Kalah 10% (−1)
    E = (+1)(0,7) + (0)(0,2) + (−1)(0,1)
      = 0,7 + 0 − 0,1 = 0,6
    → posisi bagus, tapi belum pasti menang

───────────────────────────────────────────────
TIGA KONSEP YANG BERBEDA

  PELUANG          → seberapa mungkin 1 kejadian
                     selalu 0 … 1
  AVERAGE          → dari DATA yang sudah terjadi
                     (x₁+…+xₙ)/n, berubah-ubah
  EXPECTED VALUE   → dari PELUANG (teori)
                     1 angka tetap

(!) Hukum bilangan besar:
    data makin banyak → AVERAGE → EXPECTED VALUE

    Dadu: E = 3,5
          10 lempar → 3,8 ; 1 juta lempar → ≈ 3,5

───────────────────────────────────────────────
(!) EXPECTED VALUE ≠ PELUANG

    Peluang menang sama-sama 50%:
      A: M 50% | S 50% | K 0%   → E = +0,5
      B: M 50% | S 0%  | K 50%  → E =  0
    → A lebih baik! Peluang saja tidak cukup.

    Kasus khusus: skala 0/1 tanpa seri
      → E = P(menang)
    Surakarta: skala −1…+1 dan ada seri
      → v = EXPECTED VALUE, bukan peluang

───────────────────────────────────────────────
HUBUNGAN DENGAN RISET

    Q(s,a) di MCTS  = AVERAGE hasil simulasi
                      (tebakan E, makin banyak
                       simulasi makin akurat)
    v (value head)  = tebakan E dari jutaan game
                      (loss (z−v)² → v = rata-rata z)
    DATABASE        = nilai PASTI: +1 / 0 / −1
                      (permainan sempurna)

(!) Value error = v berbeda jauh dari DB
    contoh: DB = −1 (kalah), agen v = +0,6

───────────────────────────────────────────────
UJI DIRI (tutup catatan dulu)
  1. M 30% | S 50% | K 20%  → E = ?
  2. Kenapa Q makin akurat jika simulasi ditambah?
  3. Kenapa v ≠ peluang menang di Surakarta?
═══════════════════════════════════════════════
```

**Jawaban uji diri** (tulis di halaman belakang):
1. E = 0,3 − 0,2 = **0,1**, hampir seimbang.
2. Q adalah average. Menurut hukum bilangan besar, average makin mendekati expected value kalau datanya bertambah.
3. Surakarta punya seri dan memakai skala −1 sampai +1, jadi v menggabungkan peluang menang, seri, dan kalah.

**Tips:** buat ulang contoh A dan B dengan angka sendiri. Membuat contoh sendiri jauh lebih melekat daripada menyalin.
