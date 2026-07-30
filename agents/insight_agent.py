from prompts.insight_prompt import build_insight_prompt
from utils.llm import generate


class InsightAgent:

    def __init__(self, analysis_result: dict):
        self.analysis_result = analysis_result

    def run(self, feedback: str = "") -> str:
        prompt = build_insight_prompt(
            self.analysis_result,
            feedback
        )

        try:
            result = generate(prompt)
            response = result["response"]

            if not response:
                raise ValueError("LLM returned an empty response.")

            return response.strip()

        except Exception as e:
            raise RuntimeError(f"Insight Agent failed: {e}")