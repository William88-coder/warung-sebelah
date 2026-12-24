import numpy as np

from warung.belajar import HARGA, LABA, M, berlatih, derajat_kolusi, jalankan
from warung.pasar import harga_bersaing, harga_monopoli, laba, permintaan


def test_harga_bersaing_adalah_keseimbangan():
    p, kisi = harga_bersaing(), np.linspace(1, 2.5, 3001)
    assert laba(kisi, p).max() <= laba(p, p) + 1e-7


def test_monopoli_lebih_mahal_dan_lebih_untung():
    n, m = harga_bersaing(), harga_monopoli()
    assert m > n and laba(m, m) > laba(n, n)


def test_permintaan_masuk_akal():
    assert permintaan(1.5, 1.5) * 2 < 1
    assert permintaan(1.4, 1.6) > permintaan(1.6, 1.4)


def test_tabel_laba_sama_dengan_rumus():
    assert np.isclose(LABA[3, 11], laba(HARGA[3], HARGA[11]))


def test_satu_langkah_q_learning():
    Q, _ = berlatih(.9, 1, pasar=1, surut=0, seed=3)
    awal = np.tile(LABA.mean(1) / .1, (2, M * M, 1))
    beda = np.argwhere(~np.isclose(Q[:, 0], awal))
    assert len(beda) <= 2  # setiap warung hanya memperbarui satu sel
    k, s, a = beda[0]
    lawan = [b for b in range(M) if np.isclose(Q[k, 0, s, a], .85 * awal[k, s, a] + .15 * (LABA[a, b] + .9 * awal[k, 0].max()))]
    assert lawan


def test_derajat_kolusi_berada_di_antara_patokan():
    dekat = lambda p: np.abs(HARGA - p).argmin()
    datar = lambda i: np.full((5, 2, 1), i)
    assert abs(derajat_kolusi(datar(dekat(harga_bersaing())))[0]) < .1
    assert derajat_kolusi(datar(dekat(harga_monopoli())))[0] > .97


def test_paksa_hanya_berlaku_sehari():
    Q, _ = berlatih(.9, 50, pasar=4)
    jejak = jalankan(Q, 3, paksa=np.full(4, 2))
    assert (jejak[0, 0] == 2).all()
