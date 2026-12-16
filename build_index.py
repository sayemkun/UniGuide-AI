
import os
import re
import json
import tempfile
import pymupdf
import numpy as np
import faiss

from sentence_transformers import SentenceTransformer
from paddleocr import PaddleOCR

PDF_FOLDER = "data/pdfs"
DB_FOLDER = "vector_db"

MODEL_NAME = "all-MiniLM-L6-v2"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# If a page has fewer than 50 characters, OCR will be used.
OCR_TEXT_THRESHOLD = 50

# OCR engine will be loaded only when needed.
ocr_engine = None


def clean_text(text):

    # Remove unwanted control characters
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', '', text)

    # Remove unnecessary spaces and line breaks
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def extract_pdf_text(pdf_path):

    global ocr_engine

    document = pymupdf.open(pdf_path)
    pages = []

    for page_number, page in enumerate(document):

        # First, extract normal PDF text
        text = clean_text(page.get_text("text"))

        # If the page has little or no text, use OCR
        if len(text) < OCR_TEXT_THRESHOLD:

            print(f"  Using OCR on page {page_number + 1}...")

            # Load OCR model only when needed
            if ocr_engine is None:
                print("  Loading PaddleOCR model...")
                ocr_engine = PaddleOCR(
                    lang="en",
                    use_textline_orientation=True
                )

            # Convert PDF page into an image
            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )

            # Create temporary image
            temp_file = tempfile.NamedTemporaryFile(
                suffix=".png",
                delete=False
            )

            image_path = temp_file.name
            temp_file.close()

            try:
                pixmap.save(image_path)

                # Run OCR
                results = ocr_engine.predict(input=image_path)

                recognized_text = []

                for result in results:
                    text_lines = result.get("rec_texts", [])
                    recognized_text.extend(text_lines)

                text = clean_text(" ".join(recognized_text))

            finally:
                # Remove temporary image
                if os.path.exists(image_path):
                    os.remove(image_path)

        # Save page if readable text exists
        if text:
            pages.append({
                "text": text,
                "page": page_number + 1,
                "source": os.path.basename(pdf_path)
            })

    document.close()

    return pages


def create_chunks(pages):

    chunks = []

    for page in pages:

        words = page["text"].split()
        start = 0

        while start < len(words):

            end = start + CHUNK_SIZE
            chunk_text = " ".join(words[start:end])

            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "source": page["source"],
                    "page": page["page"]
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def main():

    os.makedirs(DB_FOLDER, exist_ok=True)

    all_chunks = []

    if not os.path.exists(PDF_FOLDER):
        print("PDF folder not found!")
        return

    pdf_files = [
        file for file in os.listdir(PDF_FOLDER)
        if file.lower().endswith(".pdf")
    ]

    if not pdf_files:
        print("No PDF documents found!")
        return

    print("\nProcessing university documents...\n")

    for filename in pdf_files:

        pdf_path = os.path.join(PDF_FOLDER, filename)

        print("Reading:", filename)

        pages = extract_pdf_text(pdf_path)

        chunks = create_chunks(pages)

        all_chunks.extend(chunks)

    if not all_chunks:
        print("No readable text found in PDFs!")
        return

    print("\nTotal chunks:", len(all_chunks))

    print("\nLoading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    texts = [chunk["text"] for chunk in all_chunks]

    print("\nGenerating embeddings...")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    faiss.write_index(
        index,
        os.path.join(DB_FOLDER, "uniguide.index")
    )

    with open(
        os.path.join(DB_FOLDER, "chunks.json"),
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_chunks,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\n================================")
    print("INDEX CREATED SUCCESSFULLY!")
    print("Total PDFs:", len(pdf_files))
    print("Total chunks:", len(all_chunks))
    print("OCR support: ENABLED")
    print("================================")


if __name__ == "__main__":
    main()
