
import os
import json
import re
import math

import faiss
import streamlit as st
from sentence_transformers import SentenceTransformer
from google import genai


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

DB_FOLDER = "vector_db"
PDF_FOLDER = "data/pdfs"
MODEL_NAME = "all-MiniLM-L6-v2"

CANDIDATE_COUNT = 20
MAX_RESULTS = 5
RELEVANCE_RATIO = 0.75


# ==========================================================
# 2. TOKENIZE TEXT
# ==========================================================

def tokenize(text):

    return re.findall(
        r"[a-z0-9]+",
        str(text).lower()
    )


# ==========================================================
# 3. EXTRACT RELEVANT SENTENCES
# ==========================================================

def get_relevant_excerpt(
    text,
    question,
    max_sentences=2
):

    text = str(text or "").strip()

    if not text:
        return "No text passage is available."

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    question_tokens = set(
        tokenize(question)
    )

    stopwords = {
        "the", "is", "a", "an", "and", "or",
        "of", "to", "in", "on", "for", "what",
        "when", "where", "how", "does", "do",
        "did", "was", "were", "are", "will",
        "be", "it", "this", "that", "with",
        "from", "at", "by", "university"
    }

    question_tokens -= stopwords

    scored_sentences = []

    for index, sentence in enumerate(sentences):

        sentence_tokens = set(
            tokenize(sentence)
        )

        overlap = question_tokens.intersection(
            sentence_tokens
        )

        score = len(overlap)

        if score > 0:

            scored_sentences.append(
                (
                    index,
                    score,
                    sentence.strip()
                )
            )

    if not scored_sentences:

        return text[:450] + (
            "..." if len(text) > 450 else ""
        )

    scored_sentences.sort(
        key=lambda item: item[1],
        reverse=True
    )

    selected = scored_sentences[:max_sentences]

    selected.sort(
        key=lambda item: item[0]
    )

    return " ".join(
        item[2] for item in selected
    )


# ==========================================================
# 4. BUILD BM25 DATA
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


# ==========================================================
# 5. LOAD DATABASE AND EMBEDDING MODEL
# ==========================================================

@st.cache_resource
def load_system():

    index_path = os.path.join(
        DB_FOLDER,
        "uniguide.index"
    )

    chunks_path = os.path.join(
        DB_FOLDER,
        "chunks.json"
    )

    if not os.path.exists(index_path):
        return None, None, None, None

    if not os.path.exists(chunks_path):
        return None, None, None, None

    index = faiss.read_index(index_path)

    with open(
        chunks_path,
        "r",
        encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    if not isinstance(chunks, list):

        raise ValueError(
            "chunks.json must contain a list of document chunks."
        )

    model = SentenceTransformer(
        MODEL_NAME
    )

    bm25_data = build_bm25_data(
        chunks
    )

    return (
        index,
        chunks,
        model,
        bm25_data
    )


# ==========================================================
# 6. CONNECT TO GEMINI
# ==========================================================

@st.cache_resource
def load_gemini():

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:

        raise ValueError(
            "Gemini API key not found. Check your .env file."
        )

    return genai.Client(
        api_key=api_key
    )


# ==========================================================
# 7. GENERATE ANSWERS USING GEMINI
# ==========================================================

def generate_answer(
    question,
    results,
    client
):

    context = ""

    for i, result in enumerate(results, 1):

        context += f"""
Source {i}:
Document: {result['source']}
Page: {result['page']}
Content:
{result['text']}

"""

    prompt = f"""
You are UniGuide AI, a helpful university information assistant.

Answer the student's question using ONLY the university
document information provided below.

IMPORTANT RULES:

1. Answer the student's exact question directly.
2. Do not change the meaning or intent of the question.
3. Do not invent university information.
4. Do not use outside knowledge.
5. If the documents do not contain enough information,
   clearly say that the information is not available.
6. Give clear, simple and student-friendly answers.
7. Keep the answer relevant to the question.
8. Mention the document source and page when appropriate.
9. Use the actual information and dates stated in the documents.
10. Avoid unnecessary greetings or introductory sentences.
11. If the student asks for a date, provide the date directly.
12. If the student asks when an event occurs, answer with
    the event name and its date.
13. If the student asks about a university closure, explain
    the closure date directly.
14. Do not confuse an event's date with the university's
    closure date unless the document supports that connection.
15. Use only relevant information from the provided sources.
16. Do not combine unrelated information from different documents.
17. For broad questions, summarize the relevant information
    found in the available documents.
18. Do not mention unrelated information.

UNIVERSITY DOCUMENT INFORMATION:

{context}

STUDENT QUESTION:
{question}

YOUR ANSWER:
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    answer = getattr(response, "text", None)

    if not answer or not answer.strip():

        return (
            "Sorry, I couldn't generate an answer from "
            "the available information. Please try again."
        )

    return answer.strip()


# ==========================================================
# 8. HYBRID SEARCH: FAISS + BM25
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

    # Semantic retrieval using FAISS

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

    # Keyword retrieval using BM25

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

    # Reciprocal Rank Fusion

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

    # Dynamic relevance cutoff

    best_score = sorted_results[0][1]

    question_words = tokenize(question)

    if len(question_words) <= 2:
        relevance_ratio = 0.60
    else:
        relevance_ratio = RELEVANCE_RATIO

    minimum_score = best_score * relevance_ratio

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
