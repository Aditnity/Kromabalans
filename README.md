# Kromabalans

Pendeteksi *color cast* (pergeseran warna) pada foto hasil edit. Program mengukur seberapa jauh warna rata-rata foto bergeser dari netral, lalu menerjemahkannya ke bahasa fotografer: **hangat / dingin** (Temp) dan **kehijauan / magenta** (Tint).

> Status: dalam pengembangan. Logika inti sudah berjalan dan diuji dengan foto terkontrol. Antarmuka upload (drag and drop) menyusul.

## Cara kerja

```
foto JPG → resize → BGR ke LAB → pisah channel L, a, b
        → rata-rata a (tint) dan b (temp)
        → dikurangi 128 = offset
        → dibandingkan dengan batas → label
```

| Channel LAB | Setara di Lightroom | Di bawah 128 | Di atas 128 |
|---|---|---|---|
| a | Tint | hijau | magenta |
| b | Temp | dingin (biru) | hangat (kuning) |

- **Offset** = rata-rata channel − 128 (0 berarti netral).
- **Batas label:** Temp ±5, Tint ±3. Di dalam batas = Netral.
- Foto diperkecil (faktor 0.15) sebelum dianalisis agar proses cepat.

## Instalasi

Butuh Python 3.10 atau lebih baru.

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install opencv-python numpy matplotlib
```

## Cara pakai

1. Taruh foto JPG di folder projek.
2. Ubah isi `path_foto` di `color_detection.py`.
3. Jalankan:

```bash
python color_detection.py
```

Contoh keluaran:

```
Temperatur: Netral ( 0.3 )
Tint: Netral ( 0.2 )
```

## Metode pengujian

- Foto dasar: `dasar1_asli.jpg` (latar abu-abu netral, diexport dari RAW ke JPG sRGB).
- Variasi dibuat dari `dasar1_asli.jpg` di Lightroom, **satu slider digeser** (Temp atau Tint), slider lain tetap 0, lalu export. Setelah export, slider dikembalikan ke 0 sebelum variasi berikutnya.
- Slider memakai **skala JPG** (−100 sampai +100), bukan Kelvin RAW.

## Hasil uji

Format label: label temp / label tint (dengan batas awal ±5 untuk keduanya).

### Uji Temp

| No | File | Geseran | Offset temp | Offset tint | Label sistem | Subjektif |
|---|---|---|---|---|---|---|
| 1 | dasar1_asli.jpg | 0 (acuan) | +0.3 | +0.2 | Netral / Netral | Netral |
| 2 | dasar1_temp+10.jpg | Temp +10 | +6.7 | +1.0 | Hangat / Netral | Sulit dibedakan karena background putih memperparah bias mata |
| 3 | dasar1_temp+20.jpg | Temp +20 | +11.7 | +2.0 | Hangat / Netral | Sudah dipastikan menguning |
| 4 | dasar1_temp+30.jpg | Temp +30 | +16.5 | +2.6 | Hangat / Netral | Jelas hangat |
| 5 | dasar1_temp-10.jpg | Temp −10 | −6.1 | −0.2 | Dingin / Netral | Sedikit membiru jika teliti |
| 6 | dasar1_temp-20.jpg | Temp −20 | −12.6 | −0.3 | Dingin / Netral | Sudah dipastikan membiru |
| 7 | dasar1_temp-30.jpg | Temp −30 | −18.5 | +0.1 | Dingin / Netral | Jelas dingin |

### Uji Tint (hasil awal)

| Geseran | Offset temp | Offset tint |
|---|---|---|
| Tint −10 | +2.1 | −1.8 |
| Tint −20 | +4.4 | −4.1 |
| Tint −30 | +6.4 | −6.3 |
| Tint +10 | −1.4 | +1.9 |
| Tint +20 | −3.4 | +4.0 |
| Tint +30 | −5.9 | +6.4 |

## Temuan

- Arah deteksi benar pada semua uji: Temp/Tint positif menghasilkan offset positif, negatif menghasilkan offset negatif.
- Respons Temp hampir linear dan simetris: sekitar 5 sampai 6 offset per +10 slider.
- Slider Tint menghasilkan offset sekitar 3 kali lebih kecil dari Temp, sehingga batas Tint dibuat lebih sempit (±3). Pada Tint ±20 pergeseran sudah jelas terlihat secara visual, sedangkan Tint ±10 masih terlihat netral.
- **Cross-talk:** menggeser Tint juga menggeser offset temp (hijau cenderung condong kuning di ruang LAB). Menggeser Temp hampir tidak mengubah offset tint.

## Keterbatasan

- Rata-rata seluruh foto ikut dipengaruhi isi foto (misalnya meja kayu, tanaman), bukan hanya color cast.
- Foto dengan warna dominan alami (sunset, hutan) berpotensi salah dibaca sebagai color cast.
- Foto yang sangat gelap kurang dapat dipercaya karena sedikit informasi warna.
- Pengujian awal belum mencakup foto dengan kulit manusia dan foto dunia nyata.

## Rencana

- [x] Deteksi offset dan label (LAB)
- [x] Uji terkontrol Temp dan Tint
- [ ] Bungkus logika jadi fungsi di `analisis_warna.py`
- [ ] Uji foto dunia nyata (sunset, hutan, indoor)
- [ ] Antarmuka Streamlit dengan drag and drop
- [ ] Ide: pengukuran area netral, deteksi foto hitam putih, histogram, saran koreksi, before/after

## Struktur folder

```
Kromabalans/
├── color_detection.py    # skrip utama (sementara)
├── analisis_warna.py     # logika dalam bentuk fungsi (menyusul)
├── dasar1_asli.jpg       # foto dasar
├── dasar1_temp±N.jpg     # variasi uji
└── README.md
```