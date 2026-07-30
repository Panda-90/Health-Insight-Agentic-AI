"""
utils/llm.py

Centralized LLM Manager with dynamic provider selection, fallbacks, retries, and logging.
"""

from google.genai._gaos.lib.compat_errors import RateLimitError
import os
import time
import logging
from typing import Optional

# Setup pretty logging output
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("LLMManager")

class LLMManager:
    """
    Centralized Manager for handling LLM Provider fallbacks, retries, and logging.
    """
    def __init__(self):
        # Default Models Configuration
        from config import (
            GEMINI_MODEL,
            GROQ_MODEL,
            OPENROUTER_MODEL,
        )
        self.default_models = {
            "gemini": GEMINI_MODEL,
            "groq": GROQ_MODEL,
            "openrouter": OPENROUTER_MODEL
        }

    def _log_attempt(self, provider: str, model: str, attempt: int, status: str, error_msg: Optional[str] = None):
        if status == "START":
            logger.info("\n" + "="*30)
            logger.info(f"[LLM Request]")
            logger.info(f"Provider : {provider}")
            logger.info(f"Model    : {model}")
            logger.info(f"Attempt  : {attempt}")
        elif status == "SUCCESS":
            logger.info("✅ Success")
            logger.info("="*30 + "\n")
        elif status == "FAILED":
            logger.info(f"❌ Failed: {error_msg}")
            logger.info("-" * 30)

    def _gemini(self, prompt: str, model: str, temperature: float) -> dict:
        # Client initialization using google-genai or legacy google-generativeai
        import google.generativeai as genai
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable missing.")
        
        genai.configure(api_key=api_key)
        gen_model = genai.GenerativeModel(model)
        response = gen_model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(temperature=temperature)
        )
        if not response or not response.text:
            raise RuntimeError("Empty response received.")
            
        try:
            usage = response.usage_metadata
            input_tokens = usage.prompt_token_count if usage else None
            output_tokens = usage.candidates_token_count if usage else None
            total_tokens = usage.total_token_count if usage else None
        except AttributeError:
            input_tokens, output_tokens, total_tokens = None, None, None

        return {
            "text": response.text.strip(),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens
        }

    def _groq(self, prompt: str, model: str, temperature: float) -> dict:
        from groq import Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable missing.")

        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=model,
            temperature=temperature
        )
        return {
            "text": response.choices[0].message.content.strip(),
            "input_tokens": response.usage.prompt_tokens if response.usage else None,
            "output_tokens": response.usage.completion_tokens if response.usage else None,
            "total_tokens": response.usage.total_tokens if response.usage else None
        }

    def _openrouter(self, prompt: str, model: str, temperature: float) -> dict:
        from openai import OpenAI
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable missing.")

        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=model,
            temperature=temperature
        )
        return {
            "text": response.choices[0].message.content.strip(),
            "input_tokens": response.usage.prompt_tokens if response.usage else None,
            "output_tokens": response.usage.completion_tokens if response.usage else None,
            "total_tokens": response.usage.total_tokens if response.usage else None
        }

    def _execute_with_retry(self, provider: str, prompt: str, model: str, temperature: float, retries: int = 2) -> dict:
        selected_model = model or self.default_models.get(provider)
        provider_func = getattr(self, f"_{provider}", None)

        if not provider_func:
            raise ValueError(f"Provider {provider} is not supported.")

        for attempt in range(1, retries + 1):
            self._log_attempt(provider, selected_model, attempt, "START")
            try:
                start_time = time.perf_counter()
                
                result_data = provider_func(prompt, selected_model, temperature)
                
                latency = round(time.perf_counter() - start_time, 2)
                self._log_attempt(provider, selected_model, attempt, "SUCCESS")
                
                return {
                    "provider": provider,
                    "model": selected_model,
                    "response": result_data["text"],
                    "latency": latency,
                    "input_tokens": result_data["input_tokens"],
                    "output_tokens": result_data["output_tokens"],
                    "total_tokens": result_data["total_tokens"]
                }
            except Exception as e:
                error_summary = str(e).split("\n")[0] # Keep log concise
                self._log_attempt(provider, selected_model, attempt, "FAILED", error_summary)
                if attempt < retries:
                    time.sleep(1) # Brief pause before retrying
        
        raise RuntimeError(f"All retries failed for provider: {provider}")

    def generate(self, prompt: str, provider: str = "auto", model: Optional[str] = None, temperature: float = 0.7) -> dict:
        from config import PROVIDER_PRIORITY

        if provider != "auto":
            return self._execute_with_retry(provider, prompt, model, temperature)

        # Fallback Order for 'auto' mode
        fallback_chain = PROVIDER_PRIORITY
        
        for p in fallback_chain:
            try:
                # Attempt provider with 2 retries
                return self._execute_with_retry(p, prompt, model=None, temperature=temperature, retries=2)
            except Exception as e:
                # Log and fallback on ANY error (Timeout, RateLimit, Auth, etc)
                logger.info(f"🔄 Switching from {p.upper()} to next fallback provider due to error: {e}")
                continue

        raise RuntimeError("❌ All LLM providers failed in fallback chain. Please check API keys and quotas.")

# ---------------------------------------------------------
# Public API Entrypoint (Exposed function used by agents)
# ---------------------------------------------------------
llm_manager = LLMManager()

def generate(prompt: str, provider: str = "auto", model: Optional[str] = None, temperature: float = 0.7) -> dict:
    """
    Public wrapper function for agents.
    Usage:
        result = generate("Analyze this dataset", provider="auto")
        text = result["response"]
    """
    return llm_manager.generate(prompt=prompt, provider=provider, model=model, temperature=temperature)