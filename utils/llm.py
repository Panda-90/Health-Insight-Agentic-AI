"""
utils/llm.py

Centralized LLM Manager

Priority:
1. Gemini
2. Groq
3. OpenRouter
"""

from google import genai
from groq import Groq
from openai import OpenAI

from config import (
    GEMINI_API_KEY,
    GROQ_API_KEY,
    OPENROUTER_API_KEY,
)

# --------------------------
# Clients
# --------------------------

gemini_client = genai.Client(api_key=GEMINI_API_KEY)

groq_client = Groq(api_key=GROQ_API_KEY)

openrouter_client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
)


# --------------------------
# Generate Response
# --------------------------

def generate(prompt: str) -> str:

    # ---------------- Gemini ----------------

    try:
        print("\n🔹 Trying Gemini...")

        response = gemini_client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )

        print("✅ Gemini Success")

        return response.text.strip()

    except Exception as e:
        print(f"❌ Gemini Failed: {e}")

    # ---------------- Groq ----------------

    try:
        print("\n🔹 Trying Groq...")

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        )

        print("✅ Groq Success")

        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"❌ Groq Failed: {e}")

    # ---------------- OpenRouter ----------------

    try:
        print("\n🔹 Trying OpenRouter...")

        response = openrouter_client.chat.completions.create(
            model="meta-llama/llama-3.3-70b-instruct:free",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        )

        print("✅ OpenRouter Success")

        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"❌ OpenRouter Failed: {e}")

    # ---------------- All Failed ----------------

    raise RuntimeError(
        "Gemini, Groq and OpenRouter all failed."
    )