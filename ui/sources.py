
# ==========================================================
# UNIGUIDE AI - DOCUMENT SOURCES
# ==========================================================

import os

import streamlit as st

from logic import get_relevant_excerpt


# ==========================================================
# 1. DISPLAY PERMANENT SOURCE AND PDF DOWNLOAD
# ==========================================================

def render_source(
    result,
    question,
    key
):

    source_name = os.path.basename(
        str(result.get("source", "Unknown document"))
    )

    page_number = result.get("page", "Unknown")

    pdf_path = os.path.join(
        "data",
        "pdfs",
        source_name
    )

    with st.expander(
        f"📄 {source_name}  |  Page {page_number}"
    ):

        st.markdown("**Relevant passage**")

        excerpt = get_relevant_excerpt(
            result.get("text", ""),
            question
        )

        st.write(excerpt)

        st.caption(
            f"Hybrid relevance score: "
            f"{result.get('score', 0):.4f}"
        )

        if os.path.isfile(pdf_path):

            try:

                with open(pdf_path, "rb") as pdf_file:
                    pdf_bytes = pdf_file.read()

                st.download_button(
                    label="⬇️ Download Original PDF",
                    data=pdf_bytes,
                    file_name=source_name,
                    mime="application/pdf",
                    key=f"download_{key}",
                    use_container_width=True
                )

            except OSError:

                st.warning(
                    "The PDF could not be opened for download."
                )

        else:

            st.warning(
                "The original PDF could not be found "
                "in the data/pdfs folder."
            )


# ==========================================================
# 2. DISPLAY TEMPORARY UPLOADED SOURCE
# ==========================================================

def render_uploaded_source(
    result,
    question,
    key
):

    source_name = os.path.basename(
        str(result.get("source", "Unknown document"))
    )

    page_number = result.get("page", "Unknown")

    with st.expander(
        f"📄 {source_name}  |  Page {page_number}"
    ):

        st.markdown("**Relevant passage**")

        excerpt = get_relevant_excerpt(
            result.get("text", ""),
            question
        )

        st.write(excerpt)

        st.caption(
            f"Hybrid relevance score: "
            f"{result.get('score', 0):.4f}"
        )

        st.caption(
            "Temporary uploaded document — "
            "original file is not stored in the permanent database."
        )
