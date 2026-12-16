
# ==========================================================
# UNIGUIDE AI - LOGO AND HTML HELPERS
# ==========================================================

import os
import textwrap


# ==========================================================
# 1. FIND LOGO LOCATION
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
# 2. RENDER HTML
# ==========================================================

def render_html(content):

    import streamlit as st

    st.html(
        textwrap.dedent(content).strip()
    )
