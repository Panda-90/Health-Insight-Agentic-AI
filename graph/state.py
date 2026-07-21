from typing import TypedDict
import pandas as pd


class AgentState(TypedDict, total=False):
    dataset_path: str
    dataframe: pd.DataFrame
    records: list
    analysis_result: dict
    insights: str
    recommendations: str
    critic_score: int
    critic_feedback: str
    critic_verdict: str
    iteration: int