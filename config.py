"""
config.py
"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Provider
DEFAULT_PROVIDER = "auto"

# Default Models
GEMINI_MODEL = "gemini-2.0-flash"

GROQ_MODEL = "llama-3.3-70b-versatile"

OPENROUTER_MODEL = "meta-llama/llama-3.3-70b-instruct:free"

# Generation Settings
DEFAULT_TEMPERATURE = 0.7

MAX_RETRIES = 2

PROVIDER_PRIORITY = [
    "groq",
    "gemini",
    "openrouter"
]