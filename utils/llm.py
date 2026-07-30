"""
utils/llm.py

Centralized LLM Manager with dynamic provider selection.
"""

from google import genai
from groq import Groq
from openai import OpenAI

from config import (
    GEMINI_API_KEY,
    GROQ_API_KEY,
    OPENROUTER_API_KEY,
)

# Set your active provider here: "gemini", "groq", or "openrouter"
ACTIVE_PROVIDER = "groq"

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
# Provider Functions
# --------------------------

def _generate_gemini(prompt: str) -> str:
    response = gemini_client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )
    return response.text.strip()

def _generate_groq(prompt: str) -> str:
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()

def _generate_openrouter(prompt: str) -> str:
    response = openrouter_client.chat.completions.create(
        model="google/gemini-2.0-flash:free",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()

# --------------------------
# Main Generate Function
# --------------------------

def generate(prompt: str) -> str:
    providers = {
        "gemini": _generate_gemini,
        "groq": _generate_groq,
        "openrouter": _generate_openrouter
    }

    if ACTIVE_PROVIDER not in providers:
        raise ValueError(f"Invalid ACTIVE_PROVIDER: {ACTIVE_PROVIDER}. Must be one of {list(providers.keys())}")

    # Prioritize the active provider, then fallback to others
    fallback_order = [ACTIVE_PROVIDER] + [p for p in providers.keys() if p != ACTIVE_PROVIDER]

    for provider_name in fallback_order:
        try:
            print(f"\n🔹 Trying {provider_name.capitalize()}...")
            response = providers[provider_name](prompt)
            print(f"✅ {provider_name.capitalize()} Success")
            return response
        except Exception as e:
            print(f"❌ {provider_name.capitalize()} Failed: {e}")

    # If all failed
    raise RuntimeError("All LLM providers failed.")