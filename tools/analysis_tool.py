"""
tools/analysis_tool.py
Analysis Agent-er jonno numeric o categorical analysis kora hoy.
"""
import pandas as pd


NUMERIC_COLUMNS = [
    "Pre_Semester_GPA",
    "Post_Semester_GPA",
    "Weekly_GenAI_Hours",
    "Traditional_Study_Hours",
    "Perceived_AI_Dependency",
    "Anxiety_Level_During_Exams",
    "Skill_Retention_Score",
    "Tool_Diversity",
]


def records_to_dataframe(records: list) -> pd.DataFrame:
    """List of dict -> pandas DataFrame, ar numeric column gulo shothik type-e convert kora."""
    df = pd.DataFrame(records)
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def get_basic_stats(df: pd.DataFrame) -> dict:
    """Prottek numeric column-er mean, min, max, std ber kore."""
    stats = {}
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            stats[col] = {
                "mean": round(float(df[col].mean()), 2),
                "min": round(float(df[col].min()), 2),
                "max": round(float(df[col].max()), 2),
                "std": round(float(df[col].std()), 2),
            }
    return stats


def get_gpa_change(df: pd.DataFrame) -> dict:
    """Pre o Post semester GPA-er difference ber kore — overall ebong Major onujayi."""
    df = df.copy()
    df["GPA_Change"] = df["Post_Semester_GPA"] - df["Pre_Semester_GPA"]

    overall = round(float(df["GPA_Change"].mean()), 3)
    by_major = df.groupby("Major_Category")["GPA_Change"].mean().round(3).to_dict()

    return {"overall_avg_gpa_change": overall, "avg_gpa_change_by_major": by_major}


def get_correlation(df: pd.DataFrame, col_a: str, col_b: str) -> float:
    """Duita numeric column-er moddhe correlation (koto strong relation ache) ber kore."""
    return round(float(df[col_a].corr(df[col_b])), 3)


def get_group_summary(df: pd.DataFrame, group_col: str, value_col: str) -> dict:
    """Kono ekta category (jemon Burnout_Risk_Level) onujayi ekta numeric value-er average ber kore."""
    return df.groupby(group_col)[value_col].mean().round(2).to_dict()


def run_full_analysis(records: list) -> dict:
    """Shob analysis ekshathe run kore, ekta dictionary hishebe return kore."""
    df = records_to_dataframe(records)
    df["GPA_Change"] = df["Post_Semester_GPA"] - df["Pre_Semester_GPA"]

    return {
        "basic_stats": get_basic_stats(df),
        "gpa_change": get_gpa_change(df),
        "correlation_ai_hours_vs_anxiety": get_correlation(
            df, "Weekly_GenAI_Hours", "Anxiety_Level_During_Exams"
        ),
        "correlation_ai_hours_vs_gpa_change": get_correlation(
            df, "Weekly_GenAI_Hours", "GPA_Change"
        ),
        "burnout_by_dependency": get_group_summary(
            df, "Burnout_Risk_Level", "Perceived_AI_Dependency"
        ),
    }