
# ==========================================================
# GEMINI AI SERVICE
# ==========================================================

import os

import streamlit as st
from google import genai

from .config import GEMINI_MODEL


# ==========================================================
# 1. CONNECT TO GEMINI
# ==========================================================

@st.cache_resource
def load_gemini():

    # First, try loading the API key from .env
    api_key = os.getenv("GEMINI_API_KEY")

    # If not found, try Streamlit Cloud Secrets
    if not api_key:

        try:
            api_key = st.secrets.get(
                "GEMINI_API_KEY"
            )

        except Exception:
            api_key = None

    # Check whether API key exists
    if not api_key:

        raise ValueError(
            "Gemini API key not found. "
            "Check your .env file or Streamlit Secrets."
        )

    return genai.Client(
        api_key=api_key
    )


# ==========================================================
# 2. GENERATE ANSWERS USING GEMINI
# ==========================================================

def generate_answer(
    question,
    results,
    client
):

    context = ""

    for i, result in enumerate(results, 1):

        context += f"""
Source {i}:
Document: {result['source']}
Page: {result['page']}
Content:
{result['text']}

"""

    prompt = f"""
You are UniGuide AI, a helpful university information assistant.

Answer the student's question using ONLY the university
document information provided below.

IMPORTANT RULES:

1. Answer the student's exact question directly.
2. Do not change the meaning or intent of the question.
3. Do not invent university information.
4. Do not use outside knowledge.
5. If the documents do not contain enough information,
   clearly say that the information is not available.
6. Give clear, simple and student-friendly answers.
7. Keep the answer relevant to the question.
8. Mention the document source and page when appropriate.
9. Use the actual information and dates stated in the documents.
10. Avoid unnecessary greetings or introductory sentences.
11. If the student asks for a date, provide the date directly.
12. If the student asks when an event occurs, answer with
    the event name and its date.
13. If the student asks about a university closure, explain
    the closure date directly.
14. Do not confuse an event's date with the university's
    closure date unless the document supports that connection.
15. Use only relevant information from the provided sources.
16. Do not combine unrelated information from different documents.
17. For broad questions, summarize the relevant information
    found in the available documents.
18. Do not mention unrelated information.

UNIVERSITY DOCUMENT INFORMATION:

{context}

STUDENT QUESTION:
{question}

YOUR ANSWER:
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    answer = getattr(response, "text", None)

    if not answer or not answer.strip():

        return (
            "Sorry, I couldn't generate an answer from "
            "the available information. Please try again."
        )

    return answer.strip()
