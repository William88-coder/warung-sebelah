"""Latih dua AI penjual dengan tiga tingkat kesabaran, lalu uji reaksinya saat ada yang banting harga.

    python latih.py
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from warung.belajar import HARGA, LABA, M, berlatih, derajat_kolusi, jalankan
from warung.pasar import RUPIAH, harga_bersaing, harga_monopoli

AKAR = Path(__file__).parent
KESABARAN, HARI, PASAR, SETELAH = (0., .5, .95), 500_000, 200, 15


def rupiah(x):
    return round(float(x) * RUPIAH)


def banting_harga(Q):
    """Paksa warung kiri memasang harga paling untung untuk sehari, lalu lihat 15 hari berjalan."""
    tenang = jalankan(Q, 1001)
    a, b = tenang[-1]
    paksa = LABA[:, b].argmax(0)
    turun = paksa < a  # hanya pasar yang memang bisa dibanting harganya
    keadaan = tenang[-2][0] * M + tenang[-2][1]
    dengan, tanpa = (jalankan(Q, SETELAH, keadaan, p) for p in (paksa, None))
    untung = (LABA[dengan[:, 0], dengan[:, 1]] - LABA[tanpa[:, 0], tanpa[:, 1]]).sum(0)
    membalas = dengan[1, 1] < tanpa[1, 1]  # lebih murah daripada bila tidak ada yang banting harga
    return {"pasar_diuji": int(turun.sum()), "sebelum": [rupiah(HARGA[x[turun]].mean()) for x in (a, b)],
            "kiri": [rupiah(HARGA[h[0][turun]].mean()) for h in dengan],
            "kanan": [rupiah(HARGA[h[1][turun]].mean()) for h in dengan],
            "membalas": round(float(membalas[turun].mean()), 3),
            "merugi": round(float((untung[turun] < 0).mean()), 3)}


def satu(kesabaran):
    Q, riwayat = berlatih(kesabaran, HARI, PASAR)
    jejak = jalankan(Q, 1000)
    k = derajat_kolusi(jejak)
    return {"kesabaran": kesabaran, "harga": rupiah(HARGA[jejak].mean()), "derajat_kolusi": round(float(k.mean()), 3),
            "rentang_80": [round(float(v), 3) for v in np.quantile(k, (.1, .9))],
            "riwayat": [rupiah(v) for v in riwayat], "banting": banting_harga(Q)}


def main():
    with ProcessPoolExecutor(3) as kolam:
        hasil = list(kolam.map(satu, KESABARAN))
    semua = {"harga_bersaing": rupiah(harga_bersaing()), "harga_monopoli": rupiah(harga_monopoli()),
             "hari": HARI, "pasar": PASAR, "hasil": hasil}
    for h in hasil:
        print({k: v for k, v in h.items() if k != "riwayat"})
    (AKAR / "docs/hasil.json").write_text(json.dumps(semua, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
