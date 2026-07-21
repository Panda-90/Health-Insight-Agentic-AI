"""
data_agent.py
A simple agent that loads dataset and answers
questions about it using the Gemini API.
"""
import os
import json
from google import genai
from dotenv import load_dotenv
from tools.data_loader import load_csv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class DentalDataAgent:
    def __init__(self, csv_path: str):
        self.records = load_csv(csv_path)

    def summarize(self) -> str:
        """Ask Gemini to summarize the dataset in plain language."""
        if not GEMINI_API_KEY:
            return "GEMINI_API_KEY not set in .env — skipping AI summary."

        client = genai.Client(api_key=GEMINI_API_KEY)
        
        # Take a small sample to avoid exceeding context window limits
        sample_records = self.records[:50]
        
        prompt = (
            "Summarize the key trends in this dataset "
            "in 4-5 bullet points, in plain language based on this sample:\n\n"
            f"{json.dumps(sample_records, indent=2)}"
        )
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt,
        )
        return response.text

if __name__ == "__main__":
    agent = DentalDataAgent("data/ai_student_impact_dataset (1).csv")
    print("Loaded", len(agent.records), "records\n")
    print(agent.summarize())