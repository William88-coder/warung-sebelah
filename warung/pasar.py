"""Pasar es teh dengan dua warung bersebelahan.

Pembeli memilih warung kiri, warung kanan, atau tidak membeli (model permintaan logit).
Semua harga dihitung dalam satuan modal: 1 = Rp3.000, biaya membuat segelas es teh.
"""
import numpy as np

RUPIAH = 3000
MODAL, KUALITAS, KEPEKAAN = 1.0, 2.0, 0.25


def permintaan(harga, harga_lawan):
    """Bagian pembeli yang datang ke warung dengan `harga`."""
    a = np.exp((KUALITAS - harga) / KEPEKAAN)
    b = np.exp((KUALITAS - harga_lawan) / KEPEKAAN)
    return a / (a + b + 1)


def laba(harga, harga_lawan):
    return (harga - MODAL) * permintaan(harga, harga_lawan)


def harga_bersaing():
    """Keseimbangan Nash: tidak ada warung yang untung dengan mengubah harga sendirian."""
    kisi, p = np.linspace(MODAL, 2.5, 15001), 1.5
    for _ in range(200):
        p = kisi[laba(kisi, p).argmax()]
    return float(p)


def harga_monopoli():
    """Harga yang memaksimalkan laba bila kedua warung dimiliki satu orang."""
    kisi = np.linspace(MODAL, 2.5, 15001)
    return float(kisi[laba(kisi, kisi).argmax()])


def daftar_harga(n=15, lebih=.1):
    """Pilihan harga, dari sedikit di bawah harga bersaing sampai sedikit di atas monopoli."""
    bawah, atas = harga_bersaing(), harga_monopoli()
    return np.linspace(bawah - lebih * (atas - bawah), atas + lebih * (atas - bawah), n)
