# Semantic Search & LLM Application: Asisten FAQ E-commerce

> Status: draft. Bagian **Hasil Pengujian**, **Analisis**, dan **Keterbatasan** dilengkapi setelah notebook dijalankan dengan Gemini API.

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

_Akan diisi setelah notebook dijalankan dengan Gemini API._

## 4. Analisis relevansi

_Akan diisi setelah notebook dijalankan dengan Gemini API._

## 5. Keterbatasan sistem

_Akan diisi setelah notebook dijalankan dengan Gemini API._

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
