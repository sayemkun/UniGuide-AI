
# ==========================================================
# UNIGUIDE AI - CHAT INTERFACE
# ==========================================================

import streamlit as st

from .logo import render_html
from .sources import (
    render_source,
    render_uploaded_source
)


# ==========================================================
# 1. MAIN HEADER
# ==========================================================

def render_main_header():

    render_html("""
    <div class="main-header">

        <div class="header-label">
            UNIVERSITY INFORMATION SYSTEM
        </div>

        <div class="main-title">
            Your University,<br>
            One Conversation Away.
        </div>

        <div class="main-description">
            Ask questions about admission, academic regulations,
            registration, fees, notices and university services.
            Get answers based on your university documents.
        </div>

    </div>
    """)


# ==========================================================
# 2. WELCOME SCREEN
# ==========================================================

def render_welcome_screen():

    render_html("""
    <div class="welcome-card">

        <div class="welcome-icon">✦</div>

        <div class="welcome-title">
            Welcome to UniGuide AI
        </div>

        <div class="welcome-description">
            I'm here to help you find university information
            without searching through multiple documents.
            Ask me anything related to your university, and
            I'll look for the answer in the available documents.
        </div>

    </div>

    <div class="suggestion-heading">
        What would you like to know?
    </div>
    """)

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "📅  Holidays and university notices",
            key="suggestion_1",
            use_container_width=True
        ):

            return (
                "What are the university holidays and notices?"
            )

        if st.button(
            "💰  Tuition fees and payments",
            key="suggestion_2",
            use_container_width=True
        ):

            return (
                "Tell me about tuition fees and payment information."
            )

    with col2:

        if st.button(
            "📝  Admission requirements",
            key="suggestion_3",
            use_container_width=True
        ):

            return (
                "What are the admission requirements?"
            )

        if st.button(
            "📚  Academic regulations",
            key="suggestion_4",
            use_container_width=True
        ):

            return (
                "What are the university's academic regulations?"
            )

    return None


# ==========================================================
# 3. DISPLAY CHAT MESSAGES
# ==========================================================

def render_chat_messages():

    for message_index, message in enumerate(
        st.session_state.messages
    ):

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":

                previous_question = message.get(
                    "question",
                    ""
                )

                previous_sources = message.get(
                    "sources",
                    []
                )

                source_type = message.get(
                    "source_type",
                    "university"
                )

                if previous_sources:

                    render_html("""
                    <div class="source-heading">
                        📚 Sources & References
                    </div>
                    """)

                    for result_index, result in enumerate(
                        previous_sources
                    ):

                        source_key = (
                            f"history_"
                            f"{st.session_state.active_conversation_id}_"
                            f"{message_index}_"
                            f"{result_index}"
                        )

                        if source_type == "uploaded":

                            render_uploaded_source(
                                result,
                                previous_question,
                                source_key
                            )

                        else:

                            render_source(
                                result,
                                previous_question,
                                source_key
                            )


# ==========================================================
# 4. FOOTER
# ==========================================================

def render_footer():

    render_html("""
    <div class="footer">
        Powered by <span>UniGuide AI</span>
        · Intelligent University Information Assistant
    </div>
    """)
