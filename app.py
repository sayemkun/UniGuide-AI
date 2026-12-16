
# ==========================================================
# UNIGUIDE AI - MAIN APPLICATION
# ==========================================================

import streamlit as st
import faiss
import numpy as np

from dotenv import load_dotenv

from logic import (
    load_system,
    load_gemini,
    search_documents,
    generate_answer
)

from logic.uploads import (
    search_uploaded_documents,
    generate_upload_answer
)

from ui import (
    setup_page,
    render_sidebar,
    render_main_header,
    render_welcome_screen,
    render_chat_messages,
    render_source,
    render_footer
)

from ui.sources import render_uploaded_source


# ==========================================================
# 1. INITIAL SETUP
# ==========================================================

load_dotenv()

setup_page()


# ==========================================================
# 2. SESSION MANAGEMENT
# ==========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "conversations" not in st.session_state:

    st.session_state.conversations = [
        {
            "id": 0,
            "title": "New Conversation",
            "messages": []
        }
    ]

if "active_conversation_id" not in st.session_state:
    st.session_state.active_conversation_id = 0

if "uploaded_documents" not in st.session_state:
    st.session_state.uploaded_documents = {}


def save_current_conversation():

    for conversation in st.session_state.conversations:

        if conversation["id"] == st.session_state.active_conversation_id:

            conversation["messages"] = (
                st.session_state.messages.copy()
            )

            user_messages = [
                message["content"]
                for message in st.session_state.messages
                if message["role"] == "user"
            ]

            if user_messages:

                conversation["title"] = user_messages[0][:35]

            break


def open_conversation(conversation_id):

    save_current_conversation()

    for conversation in st.session_state.conversations:

        if conversation["id"] == conversation_id:

            st.session_state.active_conversation_id = conversation_id

            st.session_state.messages = (
                conversation["messages"].copy()
            )

            st.session_state.pending_question = None

            break


def create_new_conversation():

    save_current_conversation()

    new_id = max(
        [c["id"] for c in st.session_state.conversations],
        default=-1
    ) + 1

    st.session_state.conversations.append({
        "id": new_id,
        "title": "New Conversation",
        "messages": []
    })

    st.session_state.active_conversation_id = new_id
    st.session_state.messages = []
    st.session_state.pending_question = None


# ==========================================================
# 3. LOAD PERMANENT DOCUMENT DATABASE
# ==========================================================

try:

    index, chunks, model, bm25_data = load_system()

except Exception as e:

    st.error(
        f"Could not load the document database: {e}"
    )

    st.stop()


if index is None:

    st.error(
        "Document database not found. "
        "Please run build_index.py first."
    )

    st.stop()


# ==========================================================
# 4. CONNECT TO GEMINI
# ==========================================================

try:

    gemini_client = load_gemini()

except Exception as e:

    st.error(
        f"Gemini connection error: {e}"
    )

    st.stop()


# ==========================================================
# 5. RENDER SIDEBAR
# ==========================================================

render_sidebar(
    chunks_count=len(chunks),
    on_new_conversation=create_new_conversation,
    on_open_conversation=open_conversation,
    save_current_conversation=save_current_conversation,
    model=model
)


# ==========================================================
# 6. SELECT SEARCH MODE
# ==========================================================

active_id = st.session_state.active_conversation_id

search_mode = st.sidebar.radio(
    "Question Mode",
    [
        "University Knowledge Base",
        "Uploaded Documents"
    ],
    key=f"search_mode_{active_id}"
)


# ==========================================================
# 7. MAIN HEADER
# ==========================================================

render_main_header()


# ==========================================================
# 8. WELCOME SCREEN
# ==========================================================

if not st.session_state.messages:

    suggested_question = render_welcome_screen()

    if suggested_question:

        st.session_state.pending_question = suggested_question

        st.rerun()


# ==========================================================
# 9. DISPLAY PREVIOUS CHAT MESSAGES
# ==========================================================

render_chat_messages()


# ==========================================================
# 10. CHAT INPUT
# ==========================================================

question = st.chat_input(
    "Ask UniGuide anything about your university..."
)

if st.session_state.pending_question:

    question = st.session_state.pending_question

    st.session_state.pending_question = None


# ==========================================================
# 11. PROCESS STUDENT QUESTION
# ==========================================================

if question:

    question = question.strip()

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)


        # --------------------------------------------------
        # SEARCH SELECTED DOCUMENT SOURCE
        # --------------------------------------------------

        results = []

        answerable = False

        source_type = (
            "uploaded"
            if search_mode == "Uploaded Documents"
            else "university"
        )

        try:

            with st.spinner(
                "Searching documents..."
            ):

                if source_type == "university":

                    results = search_documents(
                        question,
                        index,
                        chunks,
                        model,
                        bm25_data
                    )

                else:

                    current_documents = (
                        st.session_state.uploaded_documents.get(
                            active_id,
                            {}
                        )
                    )

                    # --------------------------------------
                    # COMBINE ALL UPLOADED DOCUMENTS
                    # INTO ONE GLOBAL SEARCH INDEX
                    # --------------------------------------

                    combined_chunks = []

                    document_vectors = []

                    for filename, document in current_documents.items():

                        document_index = document.get("index")

                        document_chunks = document.get("chunks", [])

                        if document_index is None or not document_chunks:
                            continue

                        available_count = min(
                            document_index.ntotal,
                            len(document_chunks)
                        )

                        if available_count <= 0:
                            continue

                        # Retrieve existing normalized embeddings
                        vectors = document_index.reconstruct_n(
                            0,
                            available_count
                        )

                        document_vectors.append(
                            np.asarray(
                                vectors,
                                dtype="float32"
                            )
                        )

                        combined_chunks.extend(
                            document_chunks[:available_count]
                        )

                    # --------------------------------------
                    # BUILD ONE FAISS INDEX
                    # --------------------------------------

                    if document_vectors:

                        all_vectors = np.vstack(
                            document_vectors
                        )

                        global_index = faiss.IndexFlatIP(
                            all_vectors.shape[1]
                        )

                        global_index.add(
                            all_vectors
                        )

                        # ----------------------------------
                        # PERFORM ONE GLOBAL HYBRID SEARCH
                        # ----------------------------------

                        results = search_uploaded_documents(
                            question,
                            global_index,
                            combined_chunks,
                            model
                        )


        except Exception as e:

            st.error(
                f"Document search error: {e}"
            )

            results = []


        # --------------------------------------------------
        # GENERATE ANSWER
        # --------------------------------------------------

        with st.chat_message("assistant"):

            if results:

                try:

                    with st.spinner(
                        "Checking information and preparing your answer..."
                    ):

                        if source_type == "university":

                            response, answerable = generate_answer(
                                question,
                                results,
                                gemini_client
                            )

                        else:

                            response, answerable = generate_upload_answer(
                                question,
                                results,
                                gemini_client
                            )

                    st.markdown(response)

                except Exception as e:

                    response = (
                        "Sorry, I am having trouble generating "
                        "an answer right now. Please try again."
                    )

                    answerable = False

                    st.error(response)

                    st.caption(
                        f"Technical error: {e}"
                    )


                # --------------------------------------------------
                # DISPLAY SOURCES ONLY IF ANSWERABLE
                # --------------------------------------------------

                if answerable:

                    st.html("""
                    <div class="source-heading">
                        📚 Sources & References
                    </div>
                    """)

                    for result_index, result in enumerate(results):

                        source_key = (
                            f"current_"
                            f"{active_id}_"
                            f"{result_index}"
                        )

                        if source_type == "university":

                            render_source(
                                result,
                                question,
                                source_key
                            )

                        else:

                            render_uploaded_source(
                                result,
                                question,
                                source_key
                            )

            else:

                if source_type == "uploaded":

                    if not st.session_state.uploaded_documents.get(
                        active_id,
                        {}
                    ):

                        response = (
                            "Please upload at least one PDF or image "
                            "using the sidebar before asking questions "
                            "about uploaded documents."
                        )

                    else:

                        response = (
                            "Sorry, I couldn't find relevant information "
                            "in your uploaded documents. "
                            "Please try another question."
                        )

                else:

                    response = (
                        "Sorry, I couldn't find relevant information "
                        "in the available university documents. "
                        "Please try another university-related question."
                    )

                st.warning(response)


        # --------------------------------------------------
        # SAVE ASSISTANT RESPONSE
        # --------------------------------------------------

        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "sources": results if answerable else [],
            "question": question,
            "source_type": source_type
        })

        save_current_conversation()

        st.rerun()


# ==========================================================
# 12. SAVE CURRENT CONVERSATION
# ==========================================================

save_current_conversation()


# ==========================================================
# 13. FOOTER
# ==========================================================

render_footer()
