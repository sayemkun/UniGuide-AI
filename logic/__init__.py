# ==========================================================
# UNIGUIDE AI - LOGIC PACKAGE
# ==========================================================

from .config import (
    DB_FOLDER,
    PDF_FOLDER,
    MODEL_NAME,
    CANDIDATE_COUNT,
    MAX_RESULTS,
    RELEVANCE_RATIO,
    GEMINI_MODEL
)

from .text_processing import (
    tokenize,
    get_relevant_excerpt
)

from .bm25 import (
    build_bm25_data
)

from .system_loader import (
    load_system
)

from .gemini_service import (
    load_gemini,
    generate_answer
)

from .document_search import (
    search_documents
)