# Hasil Uji Retrieval & Jawaban LLM

Embedding: `gemini-embedding-001` (768 dimensi), index FAISS `IndexFlatIP` (cosine), top-k = 3, LLM: `gemini-3.5-flash-lite`.
File ini dibuat otomatis oleh notebook (section 8).

## Ringkasan metrik retrieval

| Kelompok | Jumlah query | Hit@1 | Hit@3 | MRR | Rata-rata skor top-1 |
|---|---|---|---|---|---|
| jelas ada | 2 | 1.00 | 1.00 | 1.00 | 0.783 |
| parafrase | 6 | 0.83 | 1.00 | 0.92 | 0.768 |
| SEMUA (bisa dijawab) | 8 | 0.88 | 1.00 | 0.94 | 0.771 |

## Detail per query

| # | Kelompok | Query | FAQ seharusnya | Top-3 FAQ (skor) | Peringkat FAQ benar | Jawaban LLM |
|---|---|---|---|---|---|---|
| 1 | jelas ada | Metode pembayaran apa saja yang tersedia? | 17 | #17 (0.786), #22 (0.715), #20 (0.694) | 1 | Halo! Kami mendukung transfer bank, kartu kredit/debit, e-wallet, dan pembayaran melalui minimarket rekanan.<br><br>Sumber: FAQ #17 |
| 2 | jelas ada | Bagaimana cara membatalkan pesanan yang sudah saya buat? | 3 | #3 (0.780), #24 (0.704), #8 (0.691) | 1 | Halo! Pesanan Anda dapat dibatalkan melalui halaman 'Pesanan Saya' selama status masih 'Diproses'. Setelah status berubah menjadi 'Dikirim', pembatalan tidak dapat dilakukan.<br><br>Sumber: FAQ #3 |
| 3 | parafrase | Barang yang saya beli datang dalam keadaan pecah, harus bagaimana? | 16 | #16 (0.752), #54 (0.712), #24 (0.696) | 1 | Halo! Segera ambil foto/video kondisi paket saat diterima dan laporkan melalui menu komplain dalam waktu 2x24 jam sejak barang diterima.<br><br>Sumber: FAQ #16 |
| 4 | parafrase | Saya tidak ingat kata sandi akun saya, gimana cara masuk lagi? | 32 | #32 (0.769), #55 (0.706), #31 (0.646) | 1 | Halo! Untuk mengatasi kendala tersebut, Anda dapat mengikuti langkah-langkah berikut:<br>1. Klik 'Lupa Password' pada halaman login.<br>2. Masukkan email terdaftar.<br>3. Ikuti instruksi reset password yang dikirim ke email Anda.<br><br>Sumber: FAQ #32 |
| 5 | parafrase | Kalau barang sudah saya retur, kapan uang saya balik? | 25 | #25 (0.778), #27 (0.708), #24 (0.701) | 1 | Halo! Dana refund biasanya diproses dalam 3-7 hari kerja setelah barang dikembalikan diterima dan diverifikasi penjual.<br><br>Sumber: FAQ #25 |
| 6 | parafrase | bisa nyicil nggak kalau belanja di sini? | 20 | #20 (0.783), #22 (0.682), #17 (0.676) | 1 | Halo! Fitur cicilan tersedia untuk transaksi dengan kartu kredit tertentu pada nominal minimal yang ditentukan pihak bank.<br><br>Sumber: FAQ #20 |
| 7 | parafrase | Kode diskon saya ditolak terus pas mau bayar, kenapa ya? | 38 | #38 (0.747), #37 (0.710), #39 (0.664) | 1 | Halo! Kode voucher Anda mungkin tidak bisa digunakan karena sudah kedaluwarsa, tidak berlaku untuk kategori produk tersebut, atau telah mencapai batas penggunaan maksimal.<br><br>Sumber: FAQ #38 |
| 8 | parafrase | Udah lewat seminggu kok kiriman saya belum nyampe juga? | 12 | #14 (0.776), #12 (0.772), #52 (0.746) | 2 | Halo! Jika paket Anda melebihi estimasi pengiriman lebih dari 3 hari, silakan hubungi customer service dengan menyertakan nomor resi untuk ditelusuri lebih lanjut.<br><br>Sumber: FAQ #12 |
| 9 | tidak ada | Apakah saya bisa membayar pakai Bitcoin atau kripto? | - | #17 (0.680), #22 (0.658), #18 (0.638) | - | Mohon maaf, informasi tersebut belum tersedia di FAQ kami. Silakan hubungi customer service melalui live chat, email resmi, atau nomor telepon di halaman bantuan.<br>Sumber: - |
| 10 | tidak ada | Apakah platform ini menjual tiket pesawat dan hotel? | - | #1 (0.661), #2 (0.648), #17 (0.640) | - | Mohon maaf, informasi tersebut belum tersedia di FAQ kami. Silakan hubungi customer service melalui live chat, email resmi, atau nomor telepon di halaman bantuan.<br><br>Sumber: - |

## Semantic search vs pencarian kata kunci (TF-IDF)

| Query | FAQ seharusnya | Peringkat (semantic) | Peringkat (kata kunci) |
|---|---|---|---|
| Metode pembayaran apa saja yang tersedia? | 17 | 1 | 1 |
| Bagaimana cara membatalkan pesanan yang sudah saya buat? | 3 | 1 | 1 |
| Barang yang saya beli datang dalam keadaan pecah, harus bagaimana? | 16 | 1 | 2 |
| Saya tidak ingat kata sandi akun saya, gimana cara masuk lagi? | 32 | 1 | tidak masuk top-3 |
| Kalau barang sudah saya retur, kapan uang saya balik? | 25 | 1 | tidak masuk top-3 |
| bisa nyicil nggak kalau belanja di sini? | 20 | 1 | tidak masuk top-3 |
| Kode diskon saya ditolak terus pas mau bayar, kenapa ya? | 38 | 1 | 2 |
| Udah lewat seminggu kok kiriman saya belum nyampe juga? | 12 | 2 | tidak masuk top-3 |
