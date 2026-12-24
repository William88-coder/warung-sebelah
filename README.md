# Warung Sebelah

Dua AI menjual es teh bersebelahan. Setiap hari masing-masing memasang harga dan hanya melihat labanya sendiri. Mereka tidak bisa saling bicara, tetapi akhirnya kompak menahan harga tinggi, dan biasanya membalas kalau ada yang banting harga.

**[Latih kedua AI langsung di browser](https://william88-coder.github.io/warung-sebelah/)**

![Dua warung dengan harga yang dipasang AI](assets/demo.jpg)

*In English: two Q-learning agents set prices in a repeated duopoly. Without communicating, patient agents settle well above the competitive price and punish price cuts. A small NumPy version of the experiment by Calvano et al. (2020), with live training in the browser.*

## Hasil

Rata-rata 200 pasar terpisah untuk setiap jenis AI, masing-masing dilatih 500.000 hari. Harga bersaing (keseimbangan Nash) adalah Rp4.419 dan harga monopoli Rp5.775.

| Yang dipikirkan AI | Harga akhir | Tingkat kolusi | Lawan membalas besoknya | Banting harga berakhir rugi |
|---|---:|---:|---:|---:|
| Laba hari ini saja (δ = 0) | Rp4.608 | 21% | 34% | 44% |
| Beberapa hari ke depan (δ = 0,5) | Rp4.840 | 41% | 60% | 66% |
| **Jangka panjang (δ = 0,95)** | **Rp5.269** | **78%** | **77%** | **82%** |

- **Tingkat kolusi:** 0% berarti labanya sama dengan bersaing, 100% sama dengan monopoli.
- **Dua kolom terakhir** berasal dari eksperimen: satu warung dipaksa memasang harga yang paling untung untuk sehari, lalu keduanya bebas memilih lagi selama 14 hari. Hanya pasar yang harganya masih bisa dibanting yang dihitung (119, 139, dan 188 pasar).

Tidak ada aturan "balas dendam" di kode. Perilaku itu muncul dari coba-coba.

## Cara kerja

1. **Pasar.** Pembeli memilih warung kiri, warung kanan, atau tidak membeli, dengan model permintaan logit.
2. **AI.** Setiap warung memakai Q-learning dengan 15 pilihan harga. Yang dilihatnya hanya kedua harga kemarin.
3. **Latihan.** Awalnya AI sering mencoba harga acak, lalu makin mengandalkan pengalamannya.
4. **Pengukuran.** Laba akhir dibandingkan dengan laba saat bersaing dan saat monopoli, yang dihitung langsung dari model pasarnya.

## Jalankan sendiri

```bash
pip install -r requirements.txt
python latih.py                      # sekitar 25 detik, memakai 3 proses
python -m pytest
python -m http.server -d docs        # demo di http://localhost:8000
```

## Batasan

- Ini pasar buatan yang sangat sederhana: dua penjual, satu barang, biaya tetap. Hasilnya menunjukkan kolusi semacam ini mungkin terjadi, bukan bahwa toko sungguhan melakukannya.
- AI yang hanya memikirkan hari ini pun berakhir sedikit di atas harga bersaing. Jadi tidak semua kenaikan harga berasal dari ancaman balasan.
- Latihannya lebih singkat daripada di penelitian aslinya.

## Rujukan

Calvano, E., Calzolari, G., Denicolò, V., dan Pastorello, S. (2020). *Artificial Intelligence, Algorithmic Pricing, and Collusion*. American Economic Review.
