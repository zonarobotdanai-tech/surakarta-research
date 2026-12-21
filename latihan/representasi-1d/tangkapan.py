"""Level 5: tangkapan lewat lintasan (loop captures).

Isi setiap fungsi yang masih berisi `raise NotImplementedError`.
Butuh papan.py Level 1-4 sudah selesai.
Jalankan:  python -m pytest -v -k level5

Ingat aturan tangkapan:
  1. Bidak menyusuri lintasannya ke salah satu arah, melewati petak kosong.
  2. Harus melewati MINIMAL SATU loop.
  3. Berhenti di bidak pertama yang ditemui:
       lawan + sudah lewat loop  -> tangkapan sah
       bidak sendiri             -> terhalang
       lawan tapi belum lewat loop -> tidak sah
  4. Petak asal bidak yang bergerak dianggap KOSONG.
"""

from papan import BLACK, EMPTY, N, WHITE, all_normal_moves, to_index

# Posisi dalam daftar lintasan (0..23) yang DIIKUTI sebuah loop.
# Loop ada di antara posisi 5->6, 11->12, 17->18, dan 23->0.
LOOP_AFTER = {5, 11, 17, 23}

INNER = 1   # lintasan dalam: baris & kolom 1 dan 4
OUTER = 2   # lintasan luar:  baris & kolom 2 dan 3

CIRCUIT_LEN = 24   # setiap lintasan: 4 garis x 6 petak = 24 entri


def opponent(player):
    """BLACK -> WHITE, WHITE -> BLACK."""
    # BLACK = 1 dan WHITE = 2, jadi jumlahnya selalu 3.
    # 3 - 1 = 2 (WHITE) dan 3 - 2 = 1 (BLACK).
    return BLACK + WHITE - player


def build_circuit(k):
    """Urutan 24 INDEKS petak (0..35) dari lintasan k (k = 1 dalam, k = 2 luar).

    Polanya, dengan a = k dan b = 5 - k:
      posisi  0-5  : baris a ke KANAN   (kolom 0 sampai 5)
      posisi  6-11 : kolom b ke BAWAH   (baris 0 sampai 5)
      posisi 12-17 : baris b ke KIRI    (kolom 5 sampai 0)
      posisi 18-23 : kolom a ke ATAS    (baris 5 sampai 0)

    Contoh lintasan dalam (k = 1) dalam koordinat:
      (1,0) (1,1) ... (1,5) | (0,4) (1,4) ... (5,4) | (4,5) ... (4,0) | (5,1) ... (0,1)
    Cocokkan dulu pola ini dengan gambar Anda di kertas!
    """
    a = k          # garis "dekat" kiri/atas: dalam = 1, luar = 2
    b = 5 - k      # garis cermin di kanan/bawah: dalam = 4, luar = 3
    circuit = []
    circuit += [to_index(a, c) for c in range(6)]         # 0-5  : baris a, kiri -> kanan
    circuit += [to_index(r, b) for r in range(6)]         # 6-11 : kolom b, atas -> bawah
    circuit += [to_index(b, c) for c in range(5, -1, -1)] # 12-17: baris b, kanan -> kiri
    circuit += [to_index(r, a) for r in range(5, -1, -1)] # 18-23: kolom a, bawah -> atas
    # Di antara tiap potongan (setelah posisi 5, 11, 17, 23) bidak berpindah
    # lewat busur loop di pojok papan; itu yang dicatat LOOP_AFTER.
    # Petak persilangan (mis. (1,1)) ada di baris a DAN kolom a, jadi muncul 2 kali.
    return circuit


def passes_loop(p, direction):
    """True jika bergerak SATU langkah dari posisi p (0..23) ke arah `direction`
    (+1 atau -1) melewati sebuah loop.
      arah +1: lewat loop jika p ada di LOOP_AFTER
      arah -1: lewat loop jika posisi tujuan (p - 1) % 24 ada di LOOP_AFTER"""
    if direction == 1:
        # Maju: loop berada tepat SETELAH posisi 5, 11, 17, 23.
        # Contoh: 5 -> 6 melewati loop.
        return p in LOOP_AFTER
    # Mundur dari p ke p-1: ini jalan yang sama dengan maju dari p-1 ke p,
    # hanya dibalik. Jadi lewat loop jika p-1 ada di LOOP_AFTER.
    # `% 24` membuat 0 - 1 menjadi 23 (lintasan melingkar).
    return (p - 1) % CIRCUIT_LEN in LOOP_AFTER


def captures_from(pos, frm, circuits):
    """Himpunan (set) semua tangkapan (frm, to) bidak di petak `frm`.

    `circuits` = list lintasan, misalnya [build_circuit(1), build_circuit(2)].
    Untuk SETIAP lintasan, untuk SETIAP posisi k di mana circuit[k] == frm
    (petak persilangan muncul dua kali!), untuk arah +1 dan -1:
      jalan paling banyak 24 langkah, hitung loop yang dilewati,
      petak frm dan petak kosong -> jalan terus,
      bidak pertama yang lain -> cek aturan, lalu berhenti.
    Jika petak frm kosong, kembalikan set()."""
    piece = pos[frm]                     # bidak yang akan menangkap
    if piece == EMPTY:                   # tidak ada bidak -> tidak ada tangkapan
        return set()
    enemy = opponent(piece)              # warna yang boleh ditangkap
    result = set()                       # set: tangkapan yang sama lewat jalur
                                         # berbeda cukup dicatat sekali

    for circuit in circuits:                         # lintasan dalam, lalu luar
        for start, square in enumerate(circuit):     # cari SEMUA posisi frm di
            if square != frm:                        # lintasan ini (petak persilangan
                continue                             # muncul 2x = 2 titik berangkat)
            for direction in (1, -1):                # telusuri ke dua arah
                p = start                            # posisi saat ini di lintasan
                loops = 0                            # jumlah loop yang sudah dilewati
                for _ in range(CIRCUIT_LEN):         # maks. 24 langkah = 1 putaran penuh
                    if passes_loop(p, direction):    # langkah ini melewati busur loop?
                        loops += 1
                    p = (p + direction) % CIRCUIT_LEN   # maju 1 posisi (melingkar)
                    target = circuit[p]              # petak papan di posisi itu
                    if target == frm:                # aturan 4: petak asal dianggap
                        continue                     # kosong, jalan terus
                    if pos[target] == EMPTY:         # petak kosong: jalan terus
                        continue
                    # Bidak pertama yang ditemui: periksa aturan 3, lalu berhenti.
                    if pos[target] == enemy and loops > 0:
                        result.add((frm, target))    # lawan + sudah lewat loop = sah
                    break                            # bidak sendiri atau lawan tanpa
                                                     # loop: terhalang, berhenti
    return result


def all_captures(pos, player, circuits):
    """Semua tangkapan milik `player` sebagai list (frm, to), urut."""
    captures = set()                             # gabungan tangkapan semua bidak
    for frm in range(N):                         # periksa ke-36 petak
        if pos[frm] == player:                   # hanya bidak milik `player`
            captures |= captures_from(pos, frm, circuits)   # |= : gabung set
    return sorted(captures)                      # set tidak berurutan -> urutkan
                                                 # (frm dulu, lalu to)


def all_moves(pos, player, neighbors, circuits):
    """Semua langkah sah `player`: langkah biasa + tangkapan, sebagai list (frm, to).
    Petunjuk: gabungkan all_normal_moves dari papan.py dengan all_captures."""
    # Langkah biasa selalu ke petak KOSONG, tangkapan selalu ke petak LAWAN,
    # jadi kedua daftar tidak pernah berisi langkah yang sama: cukup disambung.
    return all_normal_moves(pos, player, neighbors) + all_captures(pos, player, circuits)
