
# ==========================================================
# UNIGUIDE AI - PAGE SETUP
# ==========================================================

import streamlit as st

from .logo import find_logo_path
from .styles import apply_custom_styling


# ==========================================================
# 1. PAGE CONFIGURATION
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
