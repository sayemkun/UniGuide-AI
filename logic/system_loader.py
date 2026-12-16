# ==========================================================
# SYSTEM LOADER
# ==========================================================

import os
import json

import faiss
import streamlit as st

from sentence_transformers import SentenceTransformer

from .config import (
    DB_FOLDER,
    MODEL_NAME
)

from .bm25 import build_bm25_data


# ==========================================================
# 1. LOAD DATABASE AND EMBEDDING MODEL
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