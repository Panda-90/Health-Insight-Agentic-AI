"""
agents/critic_agent.py

Critic Agent:
Reviews insights and recommendations,
assigns a quality score,
and returns structured feedback.
"""

import os
import json
import re

from google import genai

from dotenv import load_dotenv

from prompts.critic_prompt import build_critic_prompt

load_dotenv()


class CriticAgent:

    def __init__(
        self,
        insights: str,
        recommendations: str,
        model_name: str = "gemini-2.0-flash"
    ):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.client = genai.Client(api_key=api_key)

        self.insights = insights
        self.recommendations = recommendations

        self.model_name = model_name

    def run(self) -> dict:

        prompt = build_critic_prompt(
            self.insights,
            self.recommendations
        )

        try:

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            cleaned = re.sub(
                r"^```json|```$",
                "",
                response.text.strip(),
                flags=re.MULTILINE
            ).strip()

            result = json.loads(cleaned)

            required = [
                "score",
                "verdict",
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
                "feedback": f"Critic Agent failed: {str(e)}"
            }