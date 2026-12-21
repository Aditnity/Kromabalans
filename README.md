# Kromabalans

Pendeteksi *color cast* (pergeseran warna) dan karakter tonal pada foto hasil edit. Foto di-upload lewat drag and drop, lalu program menampilkan:

- **Temp**: condong hangat atau dingin
- **Tint**: condong hijau atau magenta
- **Exposure**, **Contrast**, **Shadows**, **Highlights**
- Deteksi **foto hitam putih** (analisis warna dilewati, karena tidak relevan)

> Status: dalam pengembangan. Logika inti dan antarmuka Streamlit sudah berjalan. Beberapa keterbatasan yang sudah diketahui tercantum di bagian [Keterbatasan](#keterbatasan).

## Cara kerja

```
foto → resize → BGR ke LAB → pisah channel L, a, b

Temp dan Tint:
  saring piksel yang hampir netral
  → rata-rata a (tint) dan b (temp) dari piksel itu
  → dikurangi 128 = offset
  → dibandingkan dengan batas → label

Exposure, Contrast, Shadows, Highlights:
  dihitung dari channel L

Hitam putih:
  sebaran channel a dan b mendekati 0 → hitam putih
```

| Channel LAB | Setara di Lightroom | Di bawah 128 | Di atas 128 |
|---|---|---|---|
| L | Exposure | gelap | terang |
| a | Tint | hijau | magenta |
| b | Temp | dingin (biru) | hangat (kuning) |

## Rumus perhitungan

**1. Rata-rata channel** (N = jumlah piksel yang dihitung)

```
rata_a = (a₁ + a₂ + ... + a_N) / N
rata_b = (b₁ + b₂ + ... + b_N) / N
```

**2. Saringan piksel netral.** Piksel hanya ikut dirata-rata kalau warnanya dekat netral:

```
jarak_a = |a − 128|
jarak_b = |b − 128|
ikut dihitung  jika  jarak_a < batas_netral  dan  jarak_b < batas_netral
```

Nilai `batas_netral` = 25. Kalau tidak ada piksel yang lolos, dipakai semua piksel (cadangan).

**3. Offset** (selisih dari titik netral 128 pada skala 8-bit OpenCV)

```
offset_tint = rata_a − 128
offset_temp = rata_b − 128
```

**4. Aturan label**

```
offset >  +batas   →  positif  (Temp: hangat,  Tint: magenta)
offset <  −batas   →  negatif  (Temp: dingin,  Tint: hijau)
selain itu         →  Netral
```

Batas label: **Temp ±5**, **Tint ±3**.

**5. Ukuran tonal** (dari channel L, skala 0 sampai 255)

```
Exposure   = rata-rata L
Contrast   = sebaran (standar deviasi) L
Shadows    = persentase piksel dengan L < 50
Highlights = persentase piksel dengan L > 205
```

**6. Deteksi hitam putih**

```
hitam putih  jika  sebaran a < batas  dan  sebaran b < batas
```

Semua batas di bagian 5 dan 6 adalah nilai awal dan masih perlu dikalibrasi dengan lebih banyak foto.

## Instalasi

Butuh Python 3.10 atau lebih baru.

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install streamlit numpy opencv-python
```

## Cara pakai

```bash
streamlit run app.py
```

Browser terbuka otomatis. Drag and drop foto JPG atau PNG ke kotak upload.

## Metode pengujian

- Foto dasar: `dasar1_asli.jpg` (latar abu-abu netral, diexport dari RAW ke JPG sRGB).
- Variasi dibuat dari `dasar1_asli.jpg` di Lightroom, **satu slider digeser** (Temp atau Tint), slider lain tetap 0, lalu export. Setelah export, slider dikembalikan ke 0 sebelum variasi berikutnya.
- Slider memakai **skala JPG** (−100 sampai +100), bukan Kelvin RAW.
- Tabel di bawah dihitung dari rata-rata **seluruh piksel** (sebelum saringan netral ditambahkan). Dengan saringan `batas_netral = 25`, angkanya sedikit lebih kecil (contoh: Temp +30 dari +16.5 menjadi +15.4).

## Hasil uji

Format label: label temp / label tint (batas awal ±5 untuk keduanya, sebelum batas Tint diubah menjadi ±3).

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

### Uji Tint

| Geseran | Offset temp | Offset tint |
|---|---|---|
| Tint −10 | +2.1 | −1.8 |
| Tint −20 | +4.4 | −4.1 |
| Tint −30 | +6.4 | −6.3 |
| Tint +10 | −1.4 | +1.9 |
| Tint +20 | −3.4 | +4.0 |
| Tint +30 | −5.9 | +6.4 |

### Uji saringan piksel netral

Foto langit biru dengan objek yang netral dipakai untuk menguji saringan, karena langit menarik rata-rata ke arah dingin.

| Foto | Tanpa saringan | Saringan 10 | Saringan 25 |
|---|---|---|---|
| Temp +30 (studio) | +16.5 | +6.2 | +15.4 |
| Langit biru, bunga, daun | −16 | −1.0 | −3.6 |

Saringan 10 membuang terlalu banyak piksel dan menyembunyikan color cast yang nyata (Temp +30 menyusut jadi +6.2). Saringan 25 mempertahankan Temp +30 tetap terdeteksi hangat, sementara foto langit tetap terbaca netral.

## Temuan

- Arah deteksi benar pada semua uji: Temp/Tint positif menghasilkan offset positif, negatif menghasilkan offset negatif.
- Respons Temp hampir linear dan simetris: sekitar 5 sampai 6 offset per +10 slider.
- Slider Tint menghasilkan offset sekitar 3 kali lebih kecil dari Temp, sehingga batas Tint dibuat lebih sempit (±3). Pada Tint ±20 pergeseran sudah jelas terlihat secara visual, sedangkan Tint ±10 masih terlihat netral.
- **Cross-talk:** menggeser Tint juga menggeser offset temp (hijau cenderung condong kuning di ruang LAB, magenta condong biru). Menggeser Temp hampir tidak mengubah offset tint.
- **Warna alami yang luas** (langit biru) menarik rata-rata dan menyebabkan deteksi dingin yang keliru. Saringan piksel netral mengurangi masalah ini, dengan trade-off: saringan yang terlalu ketat menyembunyikan color cast yang nyata.

## Keterbatasan

- Foto dengan warna dominan alami (sunset, hutan, langit) berpotensi salah dibaca sebagai color cast. Saringan netral mengurangi, tapi tidak menghilangkan masalah ini.
- Rata-rata tidak bisa membedakan color cast dari suasana pencahayaan yang disengaja (misalnya lampu emas di interior, foto low-key).
- **Foto low-key** dengan area gelap sangat luas dapat salah terdeteksi sebagai hitam putih, karena piksel gelap hampir tidak membawa informasi warna. Perbaikan direncanakan: sebaran dihitung hanya dari piksel yang cukup terang.
- **Contrast** berbasis sebaran L bisa menilai foto low-key dramatis sebagai "kontras rendah", karena area terangnya sedikit. Ukuran yang lebih baik direncanakan.
- Label "Exposure: Gelap" tidak membedakan salah exposure dari gelap yang disengaja.
- Foto yang sangat gelap kurang dapat dipercaya untuk analisis warna.
- Pengujian terkontrol dilakukan dari JPG (skala −100 sampai +100), sehingga tidak bisa dibandingkan langsung dengan hasil dari RAW (Kelvin).
- Foto uji portret tidak disertakan di repositori karena alasan privasi.

## Rencana

- [x] Deteksi offset dan label Temp/Tint (LAB)
- [x] Uji terkontrol Temp dan Tint
- [x] Logika dalam bentuk fungsi (`analisis_warna.py`)
- [x] Antarmuka Streamlit dengan drag and drop
- [x] Saringan piksel netral (mengurangi pengaruh warna alami)
- [x] Exposure, Contrast, Shadows, Highlights
- [x] Deteksi foto hitam putih
- [ ] Perbaiki deteksi hitam putih untuk foto low-key
- [ ] Perbaiki penilaian Contrast untuk foto low-key
- [ ] Kalibrasi batas Exposure, Shadows, Highlights dengan lebih banyak foto
- [ ] Uji foto dunia nyata (sunset, hutan, indoor) secara sistematis
- [ ] Kustomisasi tampilan (tema, layout) dan deploy
- [ ] Ide: histogram, saran koreksi, before/after, konsistensi antar foto dalam satu set

## Struktur folder

```
Kromabalans/
├── analisis_warna.py     # logika analisis (fungsi)
├── app.py                # antarmuka Streamlit
├── color_detection.py    # skrip awal, disimpan sebagai arsip
├── requirements.txt
├── dasar1_asli.jpg       # foto dasar
├── dasar1_temp±N.jpg     # variasi uji Temp
├── dasar1_tint±N.jpg     # variasi uji Tint
└── README.md
```