"""
agents/insight_agent.py

Insight Agent:
Converts statistical analysis into meaningful, human-readable insights
using Gemini. Supports iterative improvement through Critic feedback.
"""

import os
from google import genai
from dotenv import load_dotenv

from prompts.insight_prompt import build_insight_prompt

load_dotenv()


class InsightAgent:

    def __init__(
        self,
        analysis_result: dict,
        model_name: str = "gemini-2.0-flash"
    ):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.client = genai.Client(api_key=api_key)

        self.analysis_result = analysis_result

        self.model_name = model_name

    def run(self, feedback: str = "") -> str:

        prompt = build_insight_prompt(
            self.analysis_result,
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
                f"Insight Agent failed: {str(e)}"
            )