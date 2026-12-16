# ==========================================================
# DOCUMENT SEARCH
# ==========================================================

import math

from .config import (
    CANDIDATE_COUNT,
    MAX_RESULTS,
    RELEVANCE_RATIO
)

from .text_processing import tokenize


# ==========================================================
# 1. HYBRID SEARCH: FAISS + BM25
# ==========================================================

def search_documents(
    question,
    index,
    chunks,
    model,
    bm25_data
):

    query_tokens = tokenize(question)

    if not query_tokens or not chunks:
        return []

    candidate_count = min(
        CANDIDATE_COUNT,
        index.ntotal,
        len(chunks)
    )

    if candidate_count <= 0:
        return []

    # ------------------------------------------------------
    # SEMANTIC RETRIEVAL USING FAISS
    # ------------------------------------------------------

    query_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    semantic_scores, semantic_indices = index.search(
        query_embedding,
        candidate_count
    )

    semantic_ranks = {}

    for rank, (score, idx) in enumerate(
        zip(
            semantic_scores[0],
            semantic_indices[0]
        ),
        start=1
    ):

        if 0 <= idx < len(chunks):

            semantic_ranks[int(idx)] = {
                "rank": rank,
                "raw_score": float(score)
            }

    # ------------------------------------------------------
    # KEYWORD RETRIEVAL USING BM25
    # ------------------------------------------------------

    tokenized_chunks = bm25_data[
        "tokenized_chunks"
    ]

    document_frequencies = bm25_data[
        "document_frequencies"
    ]

    average_length = bm25_data[
        "average_length"
    ]

    document_count = bm25_data[
        "document_count"
    ]

    k1 = 1.5
    b = 0.75

    bm25_scores = []

    for idx, document_tokens in enumerate(tokenized_chunks):

        term_frequencies = {}

        for token in document_tokens:

            term_frequencies[token] = (
                term_frequencies.get(token, 0) + 1
            )

        document_length = len(document_tokens)

        score = 0.0

        for token in query_tokens:

            frequency = term_frequencies.get(token, 0)

            if frequency == 0:
                continue

            document_frequency = (
                document_frequencies.get(token, 0)
            )

            idf = math.log(
                1 + (
                    document_count
                    - document_frequency
                    + 0.5
                ) / (
                    document_frequency + 0.5
                )
            )

            denominator = frequency + k1 * (
                1 - b
                + b * document_length
                / max(average_length, 1)
            )

            score += (
                idf
                * (frequency * (k1 + 1))
                / denominator
            )

        bm25_scores.append(
            (idx, score)
        )

    bm25_scores.sort(
        key=lambda item: item[1],
        reverse=True
    )

    bm25_ranks = {}

    for rank, (idx, score) in enumerate(
        bm25_scores[:candidate_count],
        start=1
    ):

        if score > 0 and idx < len(chunks):

            bm25_ranks[idx] = {
                "rank": rank,
                "raw_score": float(score)
            }

    # ------------------------------------------------------
    # RECIPROCAL RANK FUSION (RRF)
    # ------------------------------------------------------

    rrf_constant = 60

    combined_scores = {}

    all_candidate_indices = (
        set(semantic_ranks)
        | set(bm25_ranks)
    )

    for idx in all_candidate_indices:

        combined_score = 0.0

        if idx in semantic_ranks:

            combined_score += (
                1.0
                / (
                    rrf_constant
                    + semantic_ranks[idx]["rank"]
                )
            )

        if idx in bm25_ranks:

            combined_score += (
                1.0
                / (
                    rrf_constant
                    + bm25_ranks[idx]["rank"]
                )
            )

        combined_scores[idx] = combined_score

    sorted_results = sorted(
        combined_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    if not sorted_results:
        return []

    # ------------------------------------------------------
    # DYNAMIC RELEVANCE CUTOFF
    # ------------------------------------------------------

    best_score = sorted_results[0][1]

    question_words = tokenize(question)

    if len(question_words) <= 2:
        relevance_ratio = 0.60
    else:
        relevance_ratio = RELEVANCE_RATIO

    minimum_score = best_score * relevance_ratio

    # ------------------------------------------------------
    # PREPARE FINAL SEARCH RESULTS
    # ------------------------------------------------------

    results = []

    for idx, combined_score in sorted_results:

        if combined_score < minimum_score:
            break

        chunk = chunks[idx]

        results.append({
            "text": chunk.get("text", ""),
            "source": chunk.get("source", "Unknown document"),
            "page": chunk.get("page", "Unknown"),
            "score": combined_score
        })

        if len(results) >= MAX_RESULTS:
            break

    return results