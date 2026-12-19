"""Script pembuatan vector database (FAISS) dari knowledge base FAQ.

Cara pakai (dari folder project):
    python build_index.py

Langkah: baca CSV -> gabungkan kategori + pertanyaan + jawaban -> embedding Gemini
-> normalisasi -> simpan ke FAISS (IndexFlatIP = cosine similarity).
Hasil: vector_store/faq_embeddings.npy, vector_store/faq_index.faiss, vector_store/index_info.json
(format sama dengan yang dipakai notebook, jadi notebook langsung memakai hasil ini).
"""
import json
import os
from pathlib import Path

import faiss
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "ecommerce_faq_knowledge_base.csv"
VECTOR_DIR = ROOT / "vector_store"

load_dotenv(ROOT / ".env")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "gemini-embedding-001")
EMBED_DIM = 768


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY belum diisi. Salin .env.example menjadi .env lalu isi API key Anda.")

    # 1. Ingest: knowledge base asli hanya dibaca
    df = pd.read_csv(DATA_PATH)
    documents = ("Kategori: " + df["category"] + "\nPertanyaan: " + df["question"]
                 + "\nJawaban: " + df["answer"]).tolist()
    print(f"Knowledge base: {len(df)} entri, {df['category'].nunique()} kategori")

    # 2. Embed: Gemini Embeddings API (maksimal 100 teks per request)
    client = genai.Client(api_key=api_key)
    vectors = []
    for start in range(0, len(documents), 100):
        result = client.models.embed_content(
            model=EMBED_MODEL,
            contents=documents[start:start + 100],
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT", output_dimensionality=EMBED_DIM),
        )
        vectors.extend(e.values for e in result.embeddings)
    embeddings = np.array(vectors, dtype="float32")
    faiss.normalize_L2(embeddings)
    print("Shape embeddings:", embeddings.shape)
    assert embeddings.shape == (len(df), EMBED_DIM)

    # 3. Store: FAISS index
    index = faiss.IndexFlatIP(EMBED_DIM)
    index.add(embeddings)
    assert index.ntotal == len(df)

    VECTOR_DIR.mkdir(exist_ok=True)
    np.save(VECTOR_DIR / "faq_embeddings.npy", embeddings)
    faiss.write_index(index, str(VECTOR_DIR / "faq_index.faiss"))
    (VECTOR_DIR / "index_info.json").write_text(json.dumps({
        "embed_model": EMBED_MODEL,
        "dim": EMBED_DIM,
        "metric": "inner product pada vektor ternormalisasi (= cosine similarity)",
        "n_vectors": int(index.ntotal),
        "faq_ids": df["faq_id"].tolist(),
    }, indent=2), encoding="utf-8")
    print(f"Selesai: {index.ntotal} vektor tersimpan di vector_store/faq_index.faiss")


if __name__ == "__main__":
    main()
