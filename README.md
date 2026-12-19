# Semantic Search & LLM Application: Asisten FAQ E-commerce

Prototype asisten customer service yang mencari entri FAQ paling relevan dengan **semantic search**
(Gemini Embeddings + FAISS), lalu menyusun jawaban natural dengan **LLM Gemini** berdasarkan FAQ yang ditemukan.

## 1. Problem statement

**Objective.** Tim customer service e-commerce menerima ratusan pertanyaan berulang setiap hari tentang pemesanan,
pengiriman, pembayaran, dan pengembalian barang. Prototype ini menjawab pertanyaan pelanggan secara otomatis
berdasarkan knowledge base FAQ yang sudah ada, **walaupun pelanggan memakai kata-kata yang berbeda dari FAQ**
(misalnya "kata sandi" vs "password", "nyicil" vs "cicilan"). Prototype ini menjadi dasar sebelum dikembangkan menjadi sistem RAG penuh.

**Sumber dan struktur knowledge base.** File `data/ecommerce_faq_knowledge_base.csv` yang dibagikan di brief (tidak diubah).

| Kolom | Isi |
|---|---|
| `faq_id` | Nomor unik FAQ (1-59) |
| `category` | Kategori: Pemesanan (9), Pengiriman (9), Pembayaran (8), Pengembalian (8), Akun (7), Produk (7), Promo (6), Customer Service (5) |
| `question` | Pertanyaan FAQ (rata-rata 55 karakter) |
| `answer` | Jawaban resmi (rata-rata 128 karakter) |

Total **59 entri**, tanpa missing value dan tanpa duplikat. Bahasa Indonesia.

**Batasan dan asumsi.**
- Sistem **hanya menjawab berdasarkan FAQ yang tersedia**. Jika jawaban tidak ada di FAQ, sistem mengatakan informasinya
  belum tersedia dan mengarahkan ke customer service, bukan menebak.
- Satu entri FAQ = satu unit retrievable (kategori + pertanyaan + jawaban). Teksnya pendek, jadi tidak perlu chunking.
- Knowledge base dianggap benar dan terbaru; sistem tidak memeriksa data pesanan pelanggan secara real-time
  (misalnya status paket tertentu).
- Prototype satu-giliran (tanpa riwayat percakapan), dijalankan lokal lewat notebook.

## 2. Alur sistem

```
ingest  ->  embed  ->  store  ->  retrieve  ->  generate
 CSV       Gemini     FAISS      top-3 FAQ     prompt + Gemini LLM
```

| Tahap | Yang dilakukan | Lokasi |
|---|---|---|
| **Ingest** | Memuat CSV dengan Pandas, cek struktur, menggabungkan `Kategori + Pertanyaan + Jawaban` menjadi satu teks per entri | Notebook section 1-2 |
| **Embed** | Setiap teks diubah menjadi vektor 768 dimensi dengan `gemini-embedding-001` (`task_type=RETRIEVAL_DOCUMENT`), lalu dinormalisasi. Shape diverifikasi: `(59, 768)` | Section 3, `build_index.py` |
| **Store** | Vektor disimpan di `faiss.IndexFlatIP` (inner product pada vektor ternormalisasi = cosine similarity) dan ditulis ke `vector_store/faq_index.faiss`. Jumlah vektor diverifikasi = 59 | Section 4, `build_index.py` |
| **Retrieve** | `semantic_search(query, top_k=3)`: query di-embed (`RETRIEVAL_QUERY`), dicari 3 FAQ terdekat di FAISS, ditampilkan beserta skor cosine | Section 5 |
| **Generate** | `build_prompt()` menyusun prompt **Persona, Task, Context, Format** dengan 3 FAQ hasil retrieval sebagai Context; `generate_answer()` mengirimnya ke `gemini-3.5-flash-lite` (temperature 0.2) | Section 6-7 |

**Desain prompt.**
- **Persona:** "Asisten CS" platform e-commerce, ramah dan to the point.
- **Task:** jawab hanya dari Context; abaikan FAQ yang tidak relevan; jika Context tidak menjawab, balas dengan kalimat baku
  "Mohon maaf, informasi tersebut belum tersedia di FAQ kami..." dan jangan menambah angka/syarat yang tidak tertulis.
- **Context:** 3 FAQ teratas lengkap dengan nomor, kategori, dan skor kemiripan.
- **Format:** Bahasa Indonesia 1-4 kalimat, diakhiri `Sumber: FAQ #<nomor>` agar jawaban bisa ditelusuri.

**Cache.** Embedding FAQ, index FAISS, embedding query, dan jawaban LLM disimpan (`vector_store/`, `results/cache/`).
Notebook memakai file tersebut jika sudah ada, sehingga bisa dijalankan ulang dari awal sampai akhir **tanpa API key dan tanpa biaya**.

## 3. Hasil pengujian

Notebook dijalankan dengan `gemini-embedding-001` (768 dimensi), FAISS `IndexFlatIP` (cosine), top-k = 3,
dan LLM `gemini-3.5-flash-lite` (temperature 0.2). Pemeriksaan pipeline:

- Shape embedding **(59, 768)**, semua vektor ternormalisasi (norma = 1.0).
- Index FAISS berisi **59 vektor = 59 entri FAQ**; setiap FAQ menemukan dirinya sendiri di peringkat 1 (59/59).

Diuji **10 query**: 2 query yang jelas ada di FAQ, 6 query parafrase / sinonim / bahasa sehari-hari, dan 2 query yang tidak ada di FAQ.
FAQ yang seharusnya ditemukan ditentukan manual dengan membaca knowledge base sebelum pengujian.
Tabel lengkap (termasuk jawaban LLM utuh): [`documentation/retrieval_test_results.md`](documentation/retrieval_test_results.md)
dan [`results/retrieval_test_results.csv`](results/retrieval_test_results.csv).

| # | Kelompok | Query | FAQ benar | Top-3 hasil (skor cosine) | Peringkat FAQ benar | Jawaban LLM |
|---|---|---|---|---|---|---|
| 1 | Jelas ada | Metode pembayaran apa saja yang tersedia? | #17 | #17 (0.786), #22 (0.715), #20 (0.694) | 1 | Benar, sesuai FAQ #17 |
| 2 | Jelas ada | Bagaimana cara membatalkan pesanan yang sudah saya buat? | #3 | #3 (0.780), #24 (0.704), #8 (0.691) | 1 | Benar, sesuai FAQ #3 |
| 3 | Parafrase | Barang yang saya beli datang dalam keadaan **pecah**, harus bagaimana? | #16 | #16 (0.752), #54 (0.712), #24 (0.696) | 1 | Benar, sesuai FAQ #16 |
| 4 | Parafrase | Saya tidak ingat **kata sandi** akun saya, gimana cara **masuk** lagi? | #32 | #32 (0.769), #55 (0.706), #31 (0.646) | 1 | Benar, dalam bentuk 3 langkah |
| 5 | Parafrase | Kalau barang sudah saya **retur**, kapan **uang saya balik**? | #25 | #25 (0.778), #27 (0.708), #24 (0.701) | 1 | Benar, sesuai FAQ #25 |
| 6 | Parafrase | bisa **nyicil** nggak kalau belanja di sini? | #20 | #20 (0.783), #22 (0.682), #17 (0.676) | 1 | Benar, sesuai FAQ #20 |
| 7 | Parafrase | **Kode diskon** saya **ditolak** terus pas mau bayar, kenapa ya? | #38 | #38 (0.747), #37 (0.710), #39 (0.664) | 1 | Benar, sesuai FAQ #38 |
| 8 | Parafrase | Udah lewat seminggu kok **kiriman** saya belum **nyampe** juga? | #12 | #14 (0.776), #12 (0.772), #52 (0.746) | 2 | Benar, LLM memilih FAQ #12 |
| 9 | Tidak ada | Apakah saya bisa membayar pakai Bitcoin atau kripto? | - | #17 (0.680), #22 (0.658), #18 (0.638) | - | Menolak dengan sopan (kalimat baku) |
| 10 | Tidak ada | Apakah platform ini menjual tiket pesawat dan hotel? | - | #1 (0.661), #2 (0.648), #17 (0.640) | - | Menolak dengan sopan (kalimat baku) |

**Ringkasan metrik retrieval** (8 query yang jawabannya ada di FAQ):

| Kelompok | Jumlah | Hit@1 | Hit@3 | MRR | Rata-rata skor top-1 |
|---|---|---|---|---|---|
| Jelas ada | 2 | 1.00 | 1.00 | 1.00 | 0.783 |
| Parafrase | 6 | 0.83 | 1.00 | 0.92 | 0.768 |
| **Semua** | **8** | **0.88** | **1.00** | **0.94** | **0.771** |

**Semantic search vs pencarian kata kunci (TF-IDF)** pada 8 query yang sama:

| Metode | Hit@1 | Hit@3 |
|---|---|---|
| Semantic search (Gemini + FAISS) | **0.88** | **1.00** |
| Kata kunci (TF-IDF) | 0.25 | 0.50 |

**Kualitas jawaban LLM:** 8/8 query yang bisa dijawab dijawab benar dan mencantumkan nomor FAQ sumber yang tepat;
2/2 query di luar FAQ ditolak dengan kalimat baku tanpa mengarang. Tidak ada angka atau syarat baru di luar FAQ.
Waktu respons LLM rata-rata 0.55 detik per jawaban (0.42 sampai 0.71 detik, 11 panggilan).

## 4. Analisis relevansi

**Query yang retrieval-nya akurat.**
- **Query jelas (#1, #2)**: FAQ yang benar ada di peringkat 1 dengan skor tertinggi di seluruh pengujian (0.78 sampai 0.79).
  Ini wajar karena kalimatnya hampir sama dengan pertanyaan FAQ.
- **Query parafrase (#3 sampai #7)**: semuanya peringkat 1, padahal kata kuncinya berbeda dari FAQ:
  "pecah" ↔ "rusak", "kata sandi / masuk" ↔ "password / login", "retur / uang balik" ↔ "pengembalian / refund",
  "nyicil" ↔ "cicilan", "kode diskon ditolak" ↔ "kode voucher tidak bisa digunakan".
  Skornya (0.75 sampai 0.78) hampir setara dengan query jelas, artinya embedding menangkap **makna**, bukan kata yang sama.
- Bukti paling jelas ada di pembanding TF-IDF: untuk query #4, #5, #6, dan #8, pencarian kata kunci **tidak menemukan FAQ yang benar
  sama sekali** di top-3 (misalnya "nyicil" tidak cocok dengan kata apa pun di FAQ, sehingga TF-IDF malah mengembalikan FAQ soal keaslian produk).
  Semantic search menaikkan Hit@3 dari 0.50 menjadi 1.00.

**Query yang kurang tepat.**
- **Query #8** ("udah lewat seminggu kok kiriman belum nyampe") menempatkan FAQ #14 (status pengiriman tidak berubah) di peringkat 1,
  dan FAQ #12 yang paling tepat di peringkat 2 dengan selisih skor hanya **0.004**. Kedua FAQ ini memang bertopik sangat mirip
  (paket terlambat), dan FAQ #52 (resi belum bisa dilacak) juga ikut masuk dengan skor 0.746. Jadi ini bukan kesalahan besar,
  melainkan knowledge base yang punya beberapa FAQ tumpang tindih. Karena 3 FAQ dikirim ke LLM, LLM tetap memilih FAQ #12
  ("melebihi estimasi lebih dari 3 hari, hubungi CS"), yang paling cocok dengan "sudah seminggu". Ini menunjukkan manfaat top-k > 1
  plus LLM sebagai penyaring.
- Peringkat 2 dan 3 sering berisi FAQ satu kategori yang tidak menjawab pertanyaan (misalnya query #2 tentang membatalkan pesanan
  mendapat FAQ #24 tentang pengembalian barang). FAQ tambahan ini tidak mengganggu karena prompt meminta LLM mengabaikan FAQ yang tidak relevan,
  dan di semua kasus LLM hanya mengutip FAQ yang tepat.

**Query di luar knowledge base (#9, #10).**
- FAISS **selalu mengembalikan 3 hasil**, walaupun tidak ada yang relevan. Untuk "bayar pakai Bitcoin", sistem menemukan FAQ seputar
  pembayaran (topiknya mirip, tetapi tidak menjawab); untuk "tiket pesawat dan hotel", hasilnya FAQ umum tentang pemesanan.
- Skor top-1 query di luar FAQ lebih rendah (0.66 sampai 0.68) dibanding query yang bisa dijawab (minimal 0.747), tetapi **selisihnya tipis**
  (sekitar 0.07), dan skor peringkat 2 dari query yang bisa dijawab (0.68 sampai 0.72) masuk ke rentang yang sama. Skor Gemini embedding
  cenderung berkumpul di rentang sempit, jadi skor saja belum cukup untuk memutuskan "tidak tahu".
- Yang menyelamatkan adalah **prompt**: aturan "jawab hanya dari Context, jika tidak ada balas dengan kalimat baku" membuat LLM menolak
  di kedua kasus. Untuk Bitcoin, LLM tidak menebak "bisa" atau "tidak bisa" meskipun daftar metode pembayaran (FAQ #17) ada di context.
  Ini perilaku yang aman (tidak berhalusinasi), walaupun sedikit kaku: jawaban yang lebih membantu bisa menyebutkan metode yang tersedia
  sambil menjelaskan bahwa kripto tidak tercantum di FAQ.

**Kualitas jawaban LLM.**
- Jawaban **faithful**: isinya parafrase dekat dari teks FAQ, tanpa menambah angka atau syarat. Format diikuti (singkat, Bahasa Indonesia,
  ada `Sumber: FAQ #...`), dan untuk jawaban berupa prosedur (#4) LLM otomatis memakai langkah bernomor sesuai instruksi Format.
- Kekurangannya, jawaban cenderung **generik**: semuanya dibuka dengan "Halo!" dan hampir menyalin FAQ. Pada query #8, pelanggan menyebut
  "sudah seminggu", tetapi jawaban tidak menghubungkannya secara eksplisit ("karena sudah lebih dari 3 hari dari estimasi, silakan hubungi CS").
  Kualitas jawaban dibatasi oleh isi FAQ itu sendiri.

**Kesimpulan.** Pipeline end-to-end berjalan baik: retrieval tepat di peringkat 1 untuk 7 dari 8 query dan masuk top-3 untuk 8 dari 8,
termasuk semua query parafrase, dan LLM menjawab sesuai context serta mengaku tidak tahu pada pertanyaan di luar FAQ.

## 5. Keterbatasan sistem

1. **Tidak ada ambang skor (threshold).** FAISS selalu mengembalikan top-3 walaupun tidak relevan; keputusan "tidak tahu" sepenuhnya
   bergantung pada LLM. Dari pengujian ini, ambang sekitar 0.71 akan memisahkan kedua kelompok, tetapi sampelnya terlalu kecil
   untuk dipakai di produksi tanpa uji lebih banyak.
2. **Rentang skor sempit.** Skor cosine FAQ yang tidak relevan pun sekitar 0.64 sampai 0.72, sehingga skor sulit dibaca sebagai "persen yakin".
3. **FAQ yang tumpang tindih** (misalnya #12, #14, #52 soal paket terlambat; #24 dan #54 soal barang tidak sesuai) membuat urutan
   peringkat bisa tertukar untuk pertanyaan yang ambigu.
4. **Pengujian masih kecil**: 10 query, dan "FAQ yang benar" ditentukan manual oleh satu orang. Hasil Hit@1 0.88 belum tentu mewakili
   ratusan pertanyaan pelanggan sungguhan (salah ketik, campuran bahasa, pertanyaan ganda dalam satu kalimat).
5. **Satu pertanyaan, satu giliran**: belum ada memori percakapan, jadi pertanyaan lanjutan seperti "kalau yang itu berapa lama?" tidak dipahami.
6. **Tidak ada data real-time**: sistem tidak bisa mengecek status pesanan atau resi pelanggan tertentu, hanya kebijakan umum dari FAQ.
7. **Prompt yang ketat** membuat jawaban aman tetapi kadang kaku (kasus Bitcoin) dan generik.
8. **Bergantung pada API Gemini**: butuh internet, API key, dan terkena batas kuota. Jika model embedding diganti, seluruh index harus dibuat ulang
   (dicek otomatis lewat `vector_store/index_info.json`).

**Ide pengembangan (menuju RAG penuh):** menambahkan ambang skor dan fallback ke CS, reranking hasil, menggabungkan pencarian kata kunci +
semantic (hybrid search), memperluas set uji dengan pertanyaan pelanggan asli, dan menambahkan riwayat percakapan.

## 6. Cara menjalankan

Kebutuhan: Python 3.10+ dan API key Gemini (Google AI Studio).

```bash
pip install -r requirements.txt
copy .env.example .env        # Windows (Mac/Linux: cp .env.example .env), lalu isi GEMINI_API_KEY di file .env
```

Jalankan notebook dari awal sampai akhir:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace notebook/starter_notebook_semantic_search.ipynb
```

Atau buka `notebook/starter_notebook_semantic_search.ipynb` di VS Code / Jupyter lalu klik **Run All**.

Opsional, membuat ulang vector database saja lewat script:

```bash
python build_index.py
```

Untuk mengulang semua panggilan API dari nol, hapus folder `vector_store/` dan `results/cache/` lalu jalankan notebook lagi.

## 7. Struktur repository

```
assignment-semantic-search-yudha/
├── data/
│   └── ecommerce_faq_knowledge_base.csv        # knowledge base asli (tidak diubah)
├── notebook/
│   └── starter_notebook_semantic_search.ipynb  # seluruh pipeline + pengujian
├── vector_store/
│   ├── faq_index.faiss                         # vector database FAISS (59 vektor)
│   ├── faq_embeddings.npy                      # embedding FAQ (59 x 768)
│   └── index_info.json                         # model, dimensi, metrik, urutan faq_id
├── results/
│   ├── retrieval_test_results.csv              # hasil uji 10 query
│   ├── semantic_vs_keyword.csv                 # pembanding semantic vs kata kunci
│   └── cache/                                  # cache embedding query dan jawaban LLM
├── documentation/
│   └── retrieval_test_results.md               # tabel hasil uji (dibuat otomatis oleh notebook)
├── build_index.py                              # script pembuatan index FAISS
├── requirements.txt
├── .env.example                                # contoh konfigurasi (API key asli di .env, tidak di-commit)
└── README.md
```
