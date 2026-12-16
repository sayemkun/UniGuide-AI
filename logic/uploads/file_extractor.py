
import os
import tempfile

import pymupdf
import streamlit as st
from paddleocr import PaddleOCR


# ==========================================================
# 1. LOAD OCR ENGINE
# ==========================================================

@st.cache_resource
def load_ocr_engine():

    return PaddleOCR(
        lang="en",
        use_textline_orientation=True
    )


# ==========================================================
# 2. CLEAN EXTRACTED TEXT
# ==========================================================

def clean_text(text):

    import re

    text = re.sub(
        r'[\x00-\x08\x0B\x0C\x0E-\x1F]',
        '',
        text
    )

    text = re.sub(
        r'\s+',
        ' ',
        text
    )

    return text.strip()


# ==========================================================
# 3. EXTRACT TEXT USING OCR
# ==========================================================

def extract_image_text(image_path):

    ocr_engine = load_ocr_engine()

    results = ocr_engine.predict(
        input=image_path
    )

    recognized_text = []

    for result in results:

        text_lines = result.get(
            "rec_texts",
            []
        )

        recognized_text.extend(text_lines)

    return clean_text(
        " ".join(recognized_text)
    )


# ==========================================================
# 4. EXTRACT TEXT FROM PDF
# ==========================================================

def extract_uploaded_pdf(file_bytes, filename):

    document = pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    )

    pages = []

    try:

        for page_number, page in enumerate(document):

            text = clean_text(
                page.get_text("text")
            )

            # Use OCR if normal text extraction fails
            if len(text) < 50:

                pixmap = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False
                )

                with tempfile.NamedTemporaryFile(
                    suffix=".png",
                    delete=False
                ) as temp_file:

                    image_path = temp_file.name

                try:

                    pixmap.save(image_path)

                    text = extract_image_text(
                        image_path
                    )

                finally:

                    if os.path.exists(image_path):
                        os.remove(image_path)

            if text:

                pages.append({
                    "text": text,
                    "source": filename,
                    "page": page_number + 1
                })

    finally:

        document.close()

    return pages


# ==========================================================
# 5. EXTRACT TEXT FROM UPLOADED IMAGE
# ==========================================================

def extract_uploaded_image(file_bytes, filename):

    extension = os.path.splitext(filename)[1].lower()

    with tempfile.NamedTemporaryFile(
        suffix=extension,
        delete=False
    ) as temp_file:

        temp_file.write(file_bytes)

        image_path = temp_file.name

    try:

        text = extract_image_text(
            image_path
        )

    finally:

        if os.path.exists(image_path):
            os.remove(image_path)

    if not text:
        return []

    return [{
        "text": text,
        "source": filename,
        "page": 1
    }]


# ==========================================================
# 6. MAIN UPLOAD EXTRACTION FUNCTION
# ==========================================================

def extract_uploaded_file(uploaded_file):

    filename = uploaded_file.name

    file_bytes = uploaded_file.getvalue()

    extension = os.path.splitext(filename)[1].lower()

    if extension == ".pdf":

        return extract_uploaded_pdf(
            file_bytes,
            filename
        )

    elif extension in [".jpg", ".jpeg", ".png"]:

        return extract_uploaded_image(
            file_bytes,
            filename
        )

    else:

        raise ValueError(
            "Unsupported file format. "
            "Please upload PDF, JPG, JPEG or PNG files."
        )
