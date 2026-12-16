# ==========================================================
# TEXT PROCESSING
# ==========================================================

import re


# ==========================================================
# 1. TOKENIZE TEXT
# ==========================================================

def tokenize(text):

    return re.findall(
        r"[a-z0-9]+",
        str(text).lower()
    )


# ==========================================================
# 2. EXTRACT RELEVANT SENTENCES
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