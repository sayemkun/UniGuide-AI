
import os
import base64
import mimetypes
import textwrap

import streamlit as st

from logic import get_relevant_excerpt


# ==========================================================
# 1. LOGO LOCATION
# ==========================================================

def find_logo_path():

    possible_paths = [
        os.path.join("assets", "uniguide_logo.webp"),
        os.path.join("assets", "uniguide_logo.webp.jpeg"),
        os.path.join("assets", "uniguide_logo.jpeg"),
        "uniguide_logo.webp",
        "uniguide_logo.webp.jpeg",
        "uniguide_logo.jpeg"
    ]

    for path in possible_paths:

        if os.path.isfile(path):
            return path

    return None


# ==========================================================
# 2. PAGE CONFIGURATION
# ==========================================================

def setup_page():

    logo_path = find_logo_path()

    st.set_page_config(
        page_title="UniGuide AI",
        page_icon=logo_path if logo_path else "🎓",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    apply_custom_styling()


# ==========================================================
# 3. HTML HELPER
# ==========================================================

def render_html(content):

    st.html(
        textwrap.dedent(content).strip()
    )


# ==========================================================
# 4. CUSTOM WEBSITE STYLING
# ==========================================================

def apply_custom_styling():

    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --background: #080E1A;
        --sidebar: #0D1626;
        --card: #111D30;
        --card-hover: #17253B;
        --border: #26364D;
        --primary: #38BDF8;
        --text: #F1F5F9;
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: var(--background);
        color: var(--text);
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1150px;
        padding-top: 2.5rem;
        padding-bottom: 5rem;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: var(--sidebar);
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1rem;
    }

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.8rem;
    }

    [data-testid="stSidebar"] p {
        color: var(--muted);
    }

    /* LOGO */

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 5px 4px 18px 4px;
    }

    .sidebar-logo {
        width: 58px;
        height: 58px;
        min-width: 58px;
        border-radius: 12px;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: center;
        background: transparent;
        box-shadow: none;
    }

    .sidebar-logo-image {
        width: 100%;
        height: 100%;
        object-fit: contain;
        display: block;
        border-radius: 12px;
    }

    .sidebar-title {
        color: #F8FAFC;
        font-size: 19px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }

    .sidebar-subtitle {
        color: #64748B;
        font-size: 10px;
        letter-spacing: 1.3px;
        text-transform: uppercase;
        margin-top: 3px;
    }

    .sidebar-section {
        color: #71839D;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin: 18px 0 5px 0;
        padding-left: 3px;
    }

    .sidebar-info {
        background: #111E31;
        border: 1px solid #26364D;
        border-radius: 13px;
        padding: 15px;
        margin-top: 4px;
    }

    .sidebar-info-title {
        color: #E2E8F0;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 7px;
    }

    .sidebar-info-text {
        color: #94A3B8;
        font-size: 11px;
        line-height: 1.7;
    }

    /* BUTTONS */

    .stButton > button {
        width: 100%;
        min-height: 42px;
        border-radius: 10px;
        border: 1px solid var(--border);
        background: #142238;
        color: #E2E8F0;
        font-weight: 600;
        font-size: 12px;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background: #1B304B;
        border-color: var(--primary);
        color: #FFFFFF;
    }

    .stDownloadButton > button {
        width: 100%;
        border-radius: 9px;
        background: #132A42;
        border: 1px solid #28506C;
        color: #7DD3FC;
        font-weight: 600;
    }

    .stDownloadButton > button:hover {
        background: #183B58;
        border-color: #38BDF8;
        color: #FFFFFF;
    }

    /* MAIN HEADER */

    .main-header {
        margin-bottom: 28px;
    }

    .header-label {
        display: inline-block;
        background: rgba(14, 165, 233, 0.12);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.25);
        padding: 7px 13px;
        border-radius: 30px;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.3px;
        margin-bottom: 18px;
    }

    .main-title {
        color: #F8FAFC;
        font-size: clamp(30px, 4vw, 43px);
        line-height: 1.2;
        font-weight: 800;
        letter-spacing: -1.6px;
        margin: 0 0 12px 0;
    }

    .main-description {
        color: #94A3B8;
        font-size: 14px;
        line-height: 1.9;
        max-width: 720px;
    }

    /* WELCOME CARD */

    .welcome-card {
        background: linear-gradient(
            135deg,
            #142943 0%,
            #101D31 55%,
            #111827 100%
        );
        border: 1px solid #2A405C;
        border-radius: 18px;
        padding: 29px;
        margin-top: 24px;
        margin-bottom: 24px;
    }

    .welcome-icon {
        width: 47px;
        height: 47px;
        border-radius: 14px;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.2);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #7DD3FC;
        font-size: 23px;
        margin-bottom: 17px;
    }

    .welcome-title {
        color: #F8FAFC;
        font-size: 23px;
        font-weight: 750;
        margin-bottom: 9px;
    }

    .welcome-description {
        color: #A6B6CA;
        font-size: 13px;
        line-height: 1.9;
        max-width: 720px;
    }

    /* SUGGESTIONS */

    .suggestion-heading {
        color: #E2E8F0;
        font-size: 13px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 12px;
    }

    /* CHAT MESSAGES */

    [data-testid="stChatMessage"] {
        background: #101B2D;
        border: 1px solid #26364D;
        border-radius: 15px;
        padding: 17px;
        margin-bottom: 14px;
    }

    [data-testid="stChatMessage"] p {
        color: #E2E8F0;
        line-height: 1.8;
        font-size: 13px;
    }

    [data-testid="stChatMessage"] h1,
    [data-testid="stChatMessage"] h2,
    [data-testid="stChatMessage"] h3 {
        color: #F8FAFC !important;
    }

    /* CHAT INPUT */

    [data-testid="stChatInput"] {
        background: #111D30 !important;
        border: 1px solid #334760 !important;
        border-radius: 15px !important;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.2);
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 1px #38BDF8;
    }

    [data-testid="stChatInput"] textarea {
        color: #F1F5F9 !important;
        background: transparent !important;
        font-size: 13px !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #71839D !important;
    }

    [data-testid="stBottom"] {
        background: linear-gradient(
            180deg,
            rgba(8, 14, 26, 0),
            #080E1A 35%
        ) !important;
    }

    /* SOURCES */

    .source-heading {
        color: #38BDF8;
        font-size: 13px;
        font-weight: 700;
        margin-top: 18px;
        margin-bottom: 10px;
    }

    [data-testid="stExpander"] {
        background: #111D30;
        border: 1px solid #293B54;
        border-radius: 12px;
        margin-bottom: 9px;
        overflow: hidden;
    }

    [data-testid="stExpander"] summary {
        color: #E2E8F0;
        font-size: 12px;
        font-weight: 600;
    }

    [data-testid="stExpander"] summary:hover {
        color: #7DD3FC;
    }

    /* ALERTS */

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    .stCaption {
        color: #71839D;
    }

    hr {
        border-color: #26364D;
    }

    /* FOOTER */

    .footer {
        text-align: center;
        color: #64748B;
        font-size: 10px;
        padding-top: 28px;
        padding-bottom: 12px;
    }

    .footer span {
        color: #38BDF8;
        font-weight: 700;
    }

    /* RESPONSIVE */

    @media (max-width: 768px) {

        .main-title {
            font-size: 30px;
        }

        .welcome-card {
            padding: 21px;
        }

        .block-container {
            padding-top: 1.2rem;
        }
    }

    </style>
    """, unsafe_allow_html=True)


# ==========================================================
# 5. DISPLAY SOURCE AND PDF DOWNLOAD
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
# 6. SIDEBAR
# ==========================================================

def render_sidebar(
    chunks_count,
    on_new_conversation,
    on_open_conversation,
    save_current_conversation
):

    with st.sidebar:

        # LOGO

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

        # CHAT HISTORY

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

        # KNOWLEDGE BASE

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


# ==========================================================
# 7. MAIN HEADER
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
# 8. WELCOME SCREEN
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
# 9. DISPLAY CHAT MESSAGES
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

                if previous_sources:

                    render_html("""
                    <div class="source-heading">
                        📚 Sources & References
                    </div>
                    """)

                    for result_index, result in enumerate(
                        previous_sources
                    ):

                        render_source(
                            result,
                            previous_question,
                            (
                                f"history_"
                                f"{st.session_state.active_conversation_id}_"
                                f"{message_index}_"
                                f"{result_index}"
                            )
                        )


# ==========================================================
# 10. FOOTER
# ==========================================================

def render_footer():

    render_html("""
    <div class="footer">
        Powered by <span>UniGuide AI</span>
        · Intelligent University Information Assistant
    </div>
    """)
