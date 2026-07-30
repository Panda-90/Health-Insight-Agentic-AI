"""
agents/critic_agent.py
"""

import json
import re

from prompts.critic_prompt import build_critic_prompt
from utils.llm import generate


class CriticAgent:

    def __init__(
        self,
        insights: str,
        recommendations: str
    ):
        self.insights = insights
        self.recommendations = recommendations

    def run(self) -> dict:

        prompt = build_critic_prompt(
            self.insights,
            self.recommendations
        )

        try:

            result = generate(prompt)
            response = result["response"]

            if not response:
                raise ValueError("LLM returned an empty response.")

            cleaned = re.sub(
                r"^```json|```$",
                "",
                response.strip(),
                flags=re.MULTILINE
            ).strip()

            result = json.loads(cleaned)

            required = [
                "overall_score",
                "category_scores",
                "verdict",
                "strengths",
                "weaknesses",
                "feedback"
            ]

            for key in required:
                if key not in result:
                    raise ValueError(f"Missing key: {key}")

            return result

        except Exception as e:

            return {
                "score": 0,
                "verdict": "FAIL",
                "feedback": f"Critic Agent failed: {e}"
            }