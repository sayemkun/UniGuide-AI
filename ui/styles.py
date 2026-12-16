
# ==========================================================
# UNIGUIDE AI - CUSTOM WEBSITE STYLING
# ==========================================================

import streamlit as st


# ==========================================================
# APPLY CUSTOM WEBSITE STYLING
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
