"""
agents/recommendation_agent.py

Recommendation Agent:
Generates practical, actionable recommendations from insights
using Gemini. Supports iterative improvement through Critic feedback.
"""

import os
from google import genai
from dotenv import load_dotenv

from prompts.recommendation_prompt import build_recommendation_prompt

load_dotenv()


class RecommendationAgent:

    def __init__(
        self,
        insights_text: str,
        model_name: str = "gemini-2.0-flash"
    ):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.client = genai.Client(api_key=api_key)

        self.insights_text = insights_text

        self.model_name = model_name

    def run(self, feedback: str = "") -> str:

        prompt = build_recommendation_prompt(
            self.insights_text,
            feedback
        )

        try:

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text.strip()

        except Exception as e:

            raise RuntimeError(
                f"Recommendation Agent failed: {str(e)}"
            )