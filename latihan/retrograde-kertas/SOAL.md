# Latihan: Retrograde Analysis di Kertas

**Tujuan:** memberi label MENANG / KALAH / SERI pada **semua** posisi sebuah permainan mini, dengan cara mundur dari posisi akhir, persis seperti algoritma yang nanti Anda pakai untuk endgame database Surakarta.

**Alat:** kertas, pensil, dan dua warna stabilo. **Jangan membuka `KUNCI.md`** sebelum Bagian A dan B selesai.

Waktu: sekitar 60–90 menit.

---

## Aturan permainan mini

- Setiap pemain punya **satu bidak**. Hitam dan Putih bergantian jalan.
- Saat giliran, pemain **wajib** memindahkan bidaknya ke petak yang **terhubung garis** dengan petaknya. Tidak boleh pass.
- Jika petak tujuan berisi bidak lawan, bidak lawan **ditangkap** dan pemain itu **langsung menang**.
- Jika permainan bisa berjalan selamanya tanpa ada yang tertangkap, hasilnya **SERI** (seri karena pengulangan, seperti di proposal Anda).

### Cara menulis posisi

Karena kedua pemain punya aturan yang sama, warna tidak penting. Yang penting hanya **siapa yang giliran jalan**. Jadi posisi ditulis sebagai:

> **(p, q)**: p = petak bidak yang **giliran jalan**, q = petak bidak **lawan**.

Contoh: (0, 2) berarti "saya di petak 0, lawan di petak 2, dan sekarang giliran saya".

Setelah saya jalan dari p ke p', giliran berpindah, jadi posisi berikutnya ditulis **(q, p')**. Urutannya terbalik karena sekarang lawan yang jalan.

### Label

| Label | Arti |
|---|---|
| **M-n** | yang giliran jalan **menang**, paling lambat dalam n ply (n langkah total kedua pemain, termasuk langkah tangkapan) |
| **K-n** | yang giliran jalan **kalah**, paling cepat setelah n ply |
| **S** | seri: tidak ada yang bisa memaksakan kemenangan |

---

## Algoritma (kerjakan persis urutan ini)

**Langkah 0. Daftar semua posisi.**

**Langkah 1. Posisi akhir.** Jika lawan berada di petak yang terhubung dengan petak saya, saya langsung menangkap. Beri label **M-1**.

**Langkah 2. Ulangi putaran berikut sampai satu putaran tidak menghasilkan label baru:**

- **(a) Cari KALAH. Aturannya: SEMUA langkah buruk.** Untuk posisi yang belum berlabel, periksa **semua** langkahnya. Jika **setiap** langkah menghasilkan posisi berlabel **M** (lawan menang), posisi ini **K-n**, dengan n = (n **terbesar** dari posisi-posisi M itu) + 1.
  Kenapa terbesar? Pihak yang kalah memilih cara kalah yang **paling lama**.

- **(b) Cari MENANG. Aturannya: CUKUP SATU langkah bagus.** Untuk posisi yang belum berlabel, jika **ada satu saja** langkah yang menghasilkan posisi berlabel **K** (lawan kalah), posisi ini **M-n**, dengan n = (n **terkecil** dari posisi-posisi K itu) + 1.
  Kenapa terkecil? Pihak yang menang memilih jalan **tercepat**.

**Langkah 3.** Semua posisi yang **tetap tanpa label** adalah **S** (seri).

Tips: catat nomor putaran di samping setiap label. Nanti Anda bisa mencocokkan bukan hanya labelnya, tetapi juga **di putaran ke berapa** label itu ditemukan.

---

## Bagian A: Garis lurus (pemanasan, banyak putaran)

```
  0 ─── 1 ─── 2 ─── 3 ─── 4
```

Petak 0 terhubung ke 1, petak 1 ke 0 dan 2, dan seterusnya. Petak 0 dan 4 **tidak** terhubung.

**A1.** Berapa banyak posisi (p, q) yang mungkin? Tulis semuanya. Petunjuk: p ≠ q.

**A2.** Tandai semua posisi **M-1**. Berapa jumlahnya?

**A3.** Jalankan putaran 1, 2, 3, … sampai berhenti. Untuk setiap putaran, catat posisi K baru dan posisi M baru beserta angka n-nya.

**A4.** Isi tabel ini (baris = p, kolom = q):

| p \ q | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | — | | | | |
| **1** | | — | | | |
| **2** | | | — | | |
| **3** | | | | — | |
| **4** | | | | | — |

**A5.** Pertanyaan:
1. Apakah ada posisi **S** di bagian ini? Jelaskan kenapa ada atau tidak ada, dengan melihat bentuk papannya.
2. Posisi (0, 4): kedua bidak di ujung, dan saya yang jalan. Siapa yang menang, dan dalam berapa ply? Tuliskan satu permainan terbaik dari kedua pihak, langkah demi langkah.
3. Kenapa "giliran jalan" bisa menjadi **kerugian** di permainan ini? Di catur, ini disebut *zugzwang*.
4. Cek simetri: apakah label (p, q) selalu sama dengan label (4−p, 4−q)? Kenapa?

---

## Bagian B: Cincin dengan ekor (muncul SERI)

```
  0 ─── 1 ─── 2
  │           │
  4 ───────── 3
  │
  5
```

Petak 0–1–2–3–4 membentuk **cincin**: 4 terhubung kembali ke 0. Petak 5 adalah **ekor** yang hanya terhubung ke 4.

**B1.** Untuk setiap petak, tulis daftar tetangganya. Ini sama dengan tabel `NEIGHBORS` di Level 4. Berapa jumlah semua posisi (p, q)?

**B2.** Tandai semua posisi **M-1**.

**B3.** Jalankan putaran sampai berhenti. Catat K dan M baru di setiap putaran.

**B4.** Isi tabel (baris = p, kolom = q):

| p \ q | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| **0** | — | | | | | |
| **1** | | — | | | | |
| **2** | | | — | | | |
| **3** | | | | — | | |
| **4** | | | | | — | |
| **5** | | | | | | — |

**B5.** Pertanyaan:
1. Ambil posisi (0, 2), yang seharusnya berlabel S. Tunjukkan dengan contoh permainan kenapa **tidak ada** yang bisa memaksakan kemenangan.
2. Di Bagian A tidak ada seri, tetapi di sini ada banyak. Apa bedanya bentuk kedua papan?
3. Kenapa bidak di **ekor** (petak 5) sering dalam bahaya? Hubungkan dengan ide Anda tentang petak pojok (Ca) di Surakarta.
4. Lintasan dalam dan luar Surakarta juga berbentuk cincin. Apa artinya bagi jumlah posisi SERI yang mungkin muncul di endgame database Surakarta?

---

## Bagian C: Menghubungkan ke algoritma Thompson

1. Di Langkah 2, kenapa (a) memakai "**semua** langkah" tetapi (b) memakai "**cukup satu** langkah"? Hubungkan dengan minimax.
2. Kenapa algoritma ini **pasti berhenti**? Petunjuk: apa yang terjadi pada jumlah posisi tanpa label di setiap putaran?
3. **Langkah mundur (un-move).** Di Bagian A, posisi (2, 1) berlabel M-1. Posisi mana saja yang bisa **menghasilkan** (2, 1) dalam satu langkah? Ingat bahwa urutan (p, q) terbalik setelah satu langkah. Inilah yang dikerjakan un-move generator di makalah Thompson.
4. Di Bagian A Anda memeriksa semua posisi di setiap putaran (maju). Thompson hanya memeriksa **induk** dari posisi yang baru berlabel (mundur). Kenapa cara Thompson jauh lebih cepat untuk database berisi jutaan posisi?
5. Di Surakarta, tangkapan mengurangi jumlah bidak. Kenapa database harus dibangun mulai dari jumlah bidak **paling sedikit**?

---

Kalau sudah selesai, cocokkan dengan `KUNCI.md`. Kalau ada label yang berbeda, telusuri ulang posisi itu dengan tangan sebelum melihat penjelasannya.
