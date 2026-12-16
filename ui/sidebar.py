
# ==========================================================
# UNIGUIDE AI - SIDEBAR
# ==========================================================

import os
import base64
import mimetypes

import streamlit as st

from .logo import find_logo_path, render_html

from logic.uploads import (
    extract_uploaded_file,
    process_uploaded_documents
)


# ==========================================================
# 1. RENDER SIDEBAR
# ==========================================================

def render_sidebar(
    chunks_count,
    on_new_conversation,
    on_open_conversation,
    save_current_conversation,
    model
):

    with st.sidebar:

        # --------------------------------------------------
        # LOGO
        # --------------------------------------------------

        logo_path = find_logo_path()

        if logo_path:

            with open(logo_path, "rb") as logo_file:

                logo_base64 = base64.b64encode(
                    logo_file.read()
                ).decode("utf-8")

            mime_type = (
                mimetypes.guess_type(logo_path)[0]
                or "image/webp"
            )

            render_html(f"""
            <div class="sidebar-brand">

                <div class="sidebar-logo">

                    <img
                        class="sidebar-logo-image"
                        src="data:{mime_type};base64,{logo_base64}"
                        alt="UniGuide AI Logo"
                    >

                </div>

                <div>
                    <div class="sidebar-title">UniGuide AI</div>
                    <div class="sidebar-subtitle">
                        University Assistant
                    </div>
                </div>

            </div>
            """)

        else:

            st.error(
                "UniGuide logo not found. "
                "Place your logo inside the assets folder "
                "or beside app.py."
            )

        st.markdown("---")

        # --------------------------------------------------
        # WORKSPACE
        # --------------------------------------------------

        render_html("""
        <div class="sidebar-section">Workspace</div>
        """)

        if st.button(
            "＋  New Conversation",
            use_container_width=True,
            key="new_conversation"
        ):

            on_new_conversation()

            st.rerun()

        # --------------------------------------------------
        # UPLOAD DOCUMENTS
        # --------------------------------------------------

        render_html("""
        <div class="sidebar-section">
            Chat with Your Documents
        </div>
        """)

        active_id = st.session_state.active_conversation_id

        upload_key = f"document_upload_{active_id}"

        uploaded_files = st.file_uploader(
            "Upload PDF or image files",
            type=["pdf", "jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key=upload_key
        )

        # Create temporary document storage
        if "uploaded_documents" not in st.session_state:

            st.session_state.uploaded_documents = {}

        # Get documents for the active conversation
        current_documents = (
            st.session_state.uploaded_documents.get(
                active_id,
                {}
            )
        )

        # Process uploaded files
        if uploaded_files:

            for uploaded_file in uploaded_files:

                filename = uploaded_file.name

                # Avoid processing the same file repeatedly
                if filename in current_documents:
                    continue

                try:

                    with st.spinner(
                        f"Processing {filename}..."
                    ):

                        pages = extract_uploaded_file(
                            uploaded_file
                        )

                        if not pages:

                            st.warning(
                                f"No readable text found in {filename}."
                            )

                            continue

                        processed = process_uploaded_documents(
                            pages,
                            model
                        )

                        if processed["index"] is None:
                            continue

                        current_documents[filename] = {
                            "chunks": processed["chunks"],
                            "index": processed["index"]
                        }

                        st.success(
                            f"{filename} processed successfully."
                        )

                except Exception as e:

                    st.error(
                        f"Could not process {filename}: {e}"
                    )

            st.session_state.uploaded_documents[
                active_id
            ] = current_documents

        # Display uploaded documents
        if current_documents:

            st.caption(
                f"{len(current_documents)} document(s) uploaded"
            )

            for filename in current_documents:

                st.caption(f"📄 {filename}")

            if st.button(
                "Clear uploaded documents",
                use_container_width=True,
                key=f"clear_uploads_{active_id}"
            ):

                st.session_state.uploaded_documents.pop(
                    active_id,
                    None
                )

                st.rerun()

        else:

            st.caption(
                "Upload documents to ask questions about them."
            )

        # --------------------------------------------------
        # CHAT HISTORY
        # --------------------------------------------------

        render_html("""
        <div class="sidebar-section">Chat History</div>
        """)

        save_current_conversation()

        previous_conversations = [
            conversation
            for conversation in reversed(
                st.session_state.conversations
            )
            if conversation["messages"]
        ]

        if previous_conversations:

            for conversation in previous_conversations:

                conversation_id = conversation["id"]

                title = conversation["title"]

                if len(title) > 35:
                    title = title[:35] + "..."

                is_active = (
                    conversation_id
                    == st.session_state.active_conversation_id
                )

                button_label = (
                    f"●  {title}"
                    if is_active
                    else f"   {title}"
                )

                if st.button(
                    button_label,
                    key=f"history_{conversation_id}",
                    use_container_width=True
                ):

                    on_open_conversation(conversation_id)

                    st.rerun()

        else:

            st.caption(
                "Your conversations will appear here."
            )

        # --------------------------------------------------
        # KNOWLEDGE BASE
        # --------------------------------------------------

        render_html("""
        <div class="sidebar-section">Knowledge Base</div>
        """)

        render_html(f"""
        <div class="sidebar-info">

            <div class="sidebar-info-title">
                <span style="color:#34D399;">●</span>
                Database Connected
            </div>

            <div class="sidebar-info-text">
                Your university document collection
                is ready for searching.
            </div>

            <div style="
                margin-top:13px;
                color:#38BDF8;
                font-size:24px;
                font-weight:800;
            ">
                {chunks_count}
            </div>

            <div style="
                color:#94A3B8;
                font-size:11px;
            ">
                Document chunks indexed
            </div>

        </div>
        """)

        # --------------------------------------------------
        # ABOUT UNIGUIDE
        # --------------------------------------------------

        render_html("""
        <div class="sidebar-section">About UniGuide</div>

        <div class="sidebar-info">

            <div class="sidebar-info-title">
                Your University Information Assistant
            </div>

            <div class="sidebar-info-text">
                UniGuide AI searches approved university
                documents and uses AI to provide relevant,
                student-friendly answers.
            </div>

        </div>
        """)

        # --------------------------------------------------
        # TECHNOLOGY
        # --------------------------------------------------

        render_html("""
        <div class="sidebar-section">Technology</div>
        """)

        st.caption("🧠 Gemini AI")
        st.caption("🔎 FAISS + BM25 Hybrid Search")
        st.caption("📚 University Document Retrieval")
        st.caption("⚡ Sentence Transformers")

        st.markdown("---")

        st.caption(
            "UniGuide AI · University Information Assistant"
        )
