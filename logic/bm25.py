# ==========================================================
# BM25 KEYWORD SEARCH
# ==========================================================

from .text_processing import tokenize


# ==========================================================
# 1. BUILD BM25 DATA
# ==========================================================

def build_bm25_data(chunks):

    tokenized_chunks = []
    document_frequencies = {}
    total_length = 0

    for chunk in chunks:

        document_text = (
            chunk.get("text", "")
            + " "
            + chunk.get("source", "")
        )

        tokens = tokenize(document_text)

        tokenized_chunks.append(tokens)

        total_length += len(tokens)

        for token in set(tokens):

            document_frequencies[token] = (
                document_frequencies.get(token, 0) + 1
            )

    average_length = (
        total_length / max(len(tokenized_chunks), 1)
    )

    return {
        "tokenized_chunks": tokenized_chunks,
        "document_frequencies": document_frequencies,
        "average_length": average_length,
        "document_count": len(tokenized_chunks)
    }