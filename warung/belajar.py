"""Dua agen Q-learning yang menentukan harga setiap hari, di banyak pasar sekaligus."""
import numpy as np

from .pasar import daftar_harga, harga_bersaing, harga_monopoli, laba

HARGA = daftar_harga()
M = len(HARGA)
LABA = laba(HARGA[:, None], HARGA[None])  # LABA[a, b]: laba bila memasang harga a dan lawan harga b


def berlatih(kesabaran, hari, pasar=100, laju=.15, surut=2e-5, seed=0, catat=2000):
    """Kembalikan (tabel Q, riwayat harga rata-rata).

    Keadaan yang dilihat agen hanyalah kedua harga kemarin. Agen tidak tahu rumus permintaan,
    tidak tahu bahwa lawannya juga belajar, dan tidak bisa berkirim pesan.
    """
    rng = np.random.default_rng(seed)
    Q = np.tile(LABA.mean(1) / (1 - kesabaran), (2, pasar, M * M, 1))
    keadaan, i, riwayat, jumlah = rng.integers(0, M * M, pasar), np.arange(pasar), [], 0.
    for t in range(hari):
        coba = rng.random((2, pasar)) < np.exp(-surut * t)
        acak = rng.integers(0, M, (2, pasar))
        a, b = (np.where(coba[k], acak[k], Q[k, i, keadaan].argmax(1)) for k in (0, 1))
        berikut = a * M + b
        for k, (sendiri, lawan) in enumerate(((a, b), (b, a))):
            target = LABA[sendiri, lawan] + kesabaran * Q[k, i, berikut].max(1)
            Q[k, i, keadaan, sendiri] += laju * (target - Q[k, i, keadaan, sendiri])
        keadaan = berikut
        jumlah += (HARGA[a] + HARGA[b]).mean() / 2
        if (t + 1) % catat == 0:
            riwayat.append(jumlah / catat)
            jumlah = 0.
    return Q, riwayat


def jalankan(Q, hari, keadaan=None, paksa=None):
    """Mainkan strategi hasil latihan tanpa coba-coba. Kembalikan indeks harga (hari, 2, pasar).

    `paksa` mengganti pilihan warung pertama pada hari pertama, untuk eksperimen banting harga.
    """
    strategi, i = Q.argmax(3), np.arange(Q.shape[1])
    keadaan = np.zeros(len(i), int) if keadaan is None else keadaan
    jejak = []
    for t in range(hari):
        a, b = strategi[0, i, keadaan], strategi[1, i, keadaan]
        if t == 0 and paksa is not None:
            a = paksa
        keadaan = a * M + b
        jejak.append((a, b))
    return np.array(jejak)


def derajat_kolusi(jejak):
    """0 = laba persis seperti saat bersaing, 1 = laba persis seperti monopoli."""
    a, b = jejak[:, 0], jejak[:, 1]
    rata = ((LABA[a, b] + LABA[b, a]) / 2).mean(0)
    n, m = harga_bersaing(), harga_monopoli()
    return (rata - laba(n, n)) / (laba(m, m) - laba(n, n))
