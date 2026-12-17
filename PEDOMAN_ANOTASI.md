# Pedoman Pelabelan: Sentimen Layanan Jalan Tol di Threads

Disusun dari pilot pelabelan, 15 Desember 2026.

Setiap unggahan diberi dua label:

- `relevan`: 1 atau 0
- `sentimen`: `negatif`, `netral`, atau `positif` (hanya diisi jika `relevan = 1`)

Isi kedua lembar secara terpisah. Jangan saling melihat label anotator lain sampai keduanya selesai.

## 1. Relevansi

Pertanyaan kunci: **Apakah unggahan ini mengatakan sesuatu tentang kondisi, layanan, atau pengalaman memakai jalan tol?**
Jika ya, `relevan = 1`. Jika tol hanya menjadi latar, lokasi, atau patokan, `relevan = 0`.

### Relevan (1)

| Kelompok | Contoh |
|---|---|
| Lalu lintas di ruas tol | macet, padat, lancar, contraflow, one way |
| Kondisi jalan dan perbaikan | jalan berlubang, bergelombang, tambal sulam, penutupan lajur |
| Transaksi dan tarif | tarif mahal/murah, e-toll error, saldo kurang di gerbang, isi saldo di gerbang, diskon tarif |
| Rest area | toilet, makanan, SPBU dan antrean solar, SPKLU, kebersihan, keamanan |
| Petugas dan layanan | derek, patroli, call center 14080/133, klaim ganti rugi, respons Jasa Marga |
| Keselamatan dan perilaku di tol | truk di lajur kanan, ODOL, kebut-kebutan, motor masuk tol, hewan di jalan tol |
| Insiden di ruas tol atau rest area | kecelakaan, kebakaran kendaraan, banjir, asap |
| Pertanyaan tentang layanan | "tarif tol Bandung–Cengkareng berapa?", "ini macet kenapa ya?" |
| **Berita, akun info, pengumuman resmi** tentang hal-hal di atas | laporan kecelakaan, info lalu lintas, pengumuman diskon tarif. **Sentimen selalu `netral`.** |
| **Meme, satir, lelucon** yang menyindir ciri atau layanan tol | "nada bergelombang layaknya tol MBZ", "baru masuk gerbang tol sudah ada rest area lagi 🤣", "kok bisa gak ketahuan petugas tol" |

### Tidak relevan (0)

| Kelompok | Contoh |
|---|---|
| Iklan dan jualan | properti "5 menit ke pintu tol", promo isi saldo e-toll, jasa travel, sewa supir |
| Tol sebagai patokan atau rute saja | "keluar tol Pandaan lalu belok kiri", "rumahku patokannya tol Jakarta–Tangerang" |
| Cerita pribadi dengan tol hanya sebagai latar | cerita sopir travel yang judes saat mampir rest area, kehilangan barang di minimarket rest area |
| Korporasi, saham, keuangan BUJT | RUPS, laba, pinjaman anak usaha |
| Politik dan kebijakan umum | "pembangunan tol era presiden X", kasus KM 50 |
| Proyek pembangunan dan pembebasan lahan | ganti rugi lahan, progres konstruksi tol baru |
| Kriminal yang hanya berlokasi di tol | penemuan jenazah di pinggir tol, penyitaan barang ilegal di ruas tol |
| CSR dan acara perusahaan | penanaman pohon, lomba, katering acara |
| Satir yang sasarannya bukan tol | lelucon yang hanya meminjam kata "tol" sebagai perumpamaan umum |
| Unggahan tanpa konteks yang cukup | "Tindakan bodoh, tidak untuk ditiru.", "📍Tol Semarang–Batang" |

## 2. Sentimen (hanya untuk `relevan = 1`)

Nilai sikap penulis **terhadap jalan tol atau layanannya**, bukan terhadap hal lain.

| Label | Kapan dipakai | Contoh |
|---|---|---|
| `negatif` | keluhan, kritik, kekesalan, sindiran negatif, rasa tidak aman | "tol japek perbaikan ga ada abisnya", "tarif tol Lampung sudah tidak masuk akal" |
| `positif` | pujian, kepuasan, rasa terbantu, menikmati pemandangan | "derek Jasa Marga datang kurang dari 30 menit", "view tol Bali Mandara bagus" |
| `netral` | berita, info, pertanyaan, saran, penjelasan tanpa penilaian | "KM 52 arah Jakarta ada perbaikan, hati-hati", "tarif tol MBZ berapa sekarang?" |

Aturan tambahan:

- **Berita dan akun info selalu `netral`**, meskipun isinya kecelakaan atau macet.
- Jika unggahan berisi pujian dan keluhan sekaligus, pilih sikap yang dominan. Jika seimbang, pilih `netral`.
- Keluhan terhadap pengguna lain di tol (truk di lajur kanan, orang yang saldonya kurang di gerbang) tetap `negatif`, karena menggambarkan pengalaman buruk di tol.

## 3. Kolom `catatan`

Isi jika ragu, misalnya "konteks kurang" atau "bisa berita, bisa ujaran". Catatan ini membantu saat diskusi perbedaan label.
