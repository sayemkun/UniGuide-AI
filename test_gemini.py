
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: Gemini API key not found in .env file.")
    raise SystemExit(1)

# Connect to Gemini
client = genai.Client(api_key=API_KEY)

try:
    print("Connecting to Google Gemini...")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Introduce yourself as the AI assistant of UniGuide AI in two sentences."
    )

    print("\nGemini Response:")
    print(response.text)

    print("\nGemini connection successful!")

except Exception as e:
    print("\nGemini connection failed.")
    print("Error:", e)

finally:
    client.close()
