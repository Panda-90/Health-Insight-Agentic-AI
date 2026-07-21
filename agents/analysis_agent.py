"""
agents/analysis_agent.py
Data Agent theke pawa records niye statistical analysis kore.
"""
from tools.analysis_tool import run_full_analysis


class AnalysisAgent:
    def __init__(self, records: list):
        self.records = records
        self.analysis = None

    def run(self) -> dict:
        """Full analysis run kore, self.analysis-e save kore, ebong return kore."""
        self.analysis = run_full_analysis(self.records)
        return self.analysis