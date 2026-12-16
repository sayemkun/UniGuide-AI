
import faiss
import numpy as np


# ==========================================================
# 1. CHUNK CONFIGURATION
# ==========================================================

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


# ==========================================================
# 2. CREATE TEXT CHUNKS
# ==========================================================

def create_upload_chunks(pages):

    chunks = []

    for page in pages:

        words = page["text"].split()

        start = 0

        while start < len(words):

            end = start + CHUNK_SIZE

            chunk_text = " ".join(
                words[start:end]
            )

            if chunk_text.strip():

                chunks.append({
                    "text": chunk_text,
                    "source": page["source"],
                    "page": page["page"]
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


# ==========================================================
# 3. CREATE TEMPORARY FAISS INDEX
# ==========================================================

def create_upload_index(chunks, model):

    if not chunks:
        return None

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(
        dimension
    )

    index.add(embeddings)

    return index


# ==========================================================
# 4. PROCESS UPLOADED DOCUMENTS
# ==========================================================

def process_uploaded_documents(pages, model):

    chunks = create_upload_chunks(
        pages
    )

    if not chunks:

        return {
            "chunks": [],
            "index": None
        }

    index = create_upload_index(
        chunks,
        model
    )

    return {
        "chunks": chunks,
        "index": index
    }
