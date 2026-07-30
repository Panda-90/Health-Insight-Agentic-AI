"""
agents/recommendation_agent.py
"""

from prompts.recommendation_prompt import build_recommendation_prompt
from utils.llm import generate


class RecommendationAgent:

    def __init__(self, insights_text: str):
        self.insights_text = insights_text

    def run(self, feedback: str = "") -> str:

        prompt = build_recommendation_prompt(
            self.insights_text,
            feedback
        )

        try:
            result = generate(prompt)
            response = result["response"]

            if not response:
                raise ValueError("LLM returned an empty response.")

            return response.strip()

        except Exception as e:
            raise RuntimeError(
                f"Recommendation Agent failed: {e}"
            )