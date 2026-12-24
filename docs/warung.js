// Pasar dan Q-learning, versi JavaScript dari warung/pasar.py dan warung/belajar.py untuk satu pasar.
const RUPIAH = 3000, MODAL = 1, KUALITAS = 2, KEPEKAAN = .25, M = 15;

function permintaan(p, q) {
  const a = Math.exp((KUALITAS - p) / KEPEKAAN), b = Math.exp((KUALITAS - q) / KEPEKAAN);
  return a / (a + b + 1);
}
const laba = (p, q) => (p - MODAL) * permintaan(p, q);
const terbaik = f => { let p = MODAL, m = -1; for (let i = 0; i <= 15000; i++) { const x = MODAL + i * 1e-4, v = f(x); if (v > m) { m = v; p = x; } } return p; };
const BERSAING = (() => { let p = 1.5; for (let i = 0; i < 25; i++) { const q = p; p = terbaik(x => laba(x, q)); } return p; })();
const MONOPOLI = terbaik(x => laba(x, x));
const HARGA = Array.from({ length: M }, (_, i) => { const l = .1 * (MONOPOLI - BERSAING); return BERSAING - l + i * (MONOPOLI - BERSAING + 2 * l) / (M - 1); });
const LABA = Float64Array.from({ length: M * M }, (_, i) => laba(HARGA[Math.floor(i / M)], HARGA[i % M]));

class Pasar {
  constructor(kesabaran, laju = .15, surut = 2e-5) {
    Object.assign(this, { kesabaran, laju, surut, hari: 0, keadaan: Math.floor(Math.random() * M * M) });
    const awal = HARGA.map((_, a) => LABA.slice(a * M, a * M + M).reduce((x, y) => x + y) / M / (1 - kesabaran));
    this.Q = [0, 1].map(() => Float64Array.from({ length: M ** 3 }, (_, i) => awal[i % M]));
  }
  pilih(k, s) { const Q = this.Q[k], o = s * M; let m = 0; for (let a = 1; a < M; a++) if (Q[o + a] > Q[o + m]) m = a; return m; }
  belajar(n) {
    let kiri = 0, kanan = 0;
    for (let t = 0; t < n; t++) {
      const e = Math.exp(-this.surut * this.hari++), s = this.keadaan;
      const a = Math.random() < e ? Math.floor(Math.random() * M) : this.pilih(0, s), b = Math.random() < e ? Math.floor(Math.random() * M) : this.pilih(1, s);
      const s2 = a * M + b;
      for (let k = 0; k < 2; k++) {
        const x = k ? b : a, y = k ? a : b, Q = this.Q[k], i = s * M + x;
        Q[i] += this.laju * (LABA[x * M + y] + this.kesabaran * Q[s2 * M + this.pilih(k, s2)] - Q[i]);
      }
      this.keadaan = s2; kiri += HARGA[a]; kanan += HARGA[b];
    }
    return [kiri / n, kanan / n];
  }
  main(n, s, paksa) {
    const a = [], b = [];
    for (let t = 0; t < n; t++) { a.push(t === 0 && paksa !== undefined ? paksa : this.pilih(0, s)); b.push(this.pilih(1, s)); s = a[t] * M + b[t]; }
    return { a, b, s };
  }
  tenang(n) {
    const h = this.main(n, this.keadaan); this.keadaan = h.s;
    let p = 0, q = 0, v = 0; h.a.forEach((a, t) => { const b = h.b[t]; p += HARGA[a] / n; q += HARGA[b] / n; v += (LABA[a * M + b] + LABA[b * M + a]) / 2 / n; });
    const n0 = laba(BERSAING, BERSAING), m0 = laba(MONOPOLI, MONOPOLI);
    return { harga: [p, q], kolusi: (v - n0) / (m0 - n0) };
  }
  // Tiga hari tenang, satu hari dipaksa, lalu kedua AI bebas memilih lagi. Dibandingkan dengan masa depan tanpa paksaan.
  // Kembalikan null bila harga yang paling untung untuk sehari memang tidak lebih murah.
  banting(n) {
    const awal = this.main(3, this.keadaan), a = this.pilih(0, awal.s), b = this.pilih(1, awal.s);
    let paksa = 0; for (let x = 1; x < M; x++) if (LABA[x * M + b] > LABA[paksa * M + b]) paksa = x;
    if (paksa >= a) return null;
    const d = this.main(n, awal.s, paksa), t = this.main(n, awal.s), untung = h => h.a.reduce((x, v, i) => x + LABA[v * M + h.b[i]], 0);
    return { paksa, a: [...awal.a, ...d.a], b: [...awal.b, ...d.b], selisih: untung(d) - untung(t), membalas: d.b[1] < t.b[1] };
  }
}
