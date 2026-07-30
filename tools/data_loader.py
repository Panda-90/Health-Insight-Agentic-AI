"""
data_loader.py
Loads and parses a standard CSV into a clean list of records.
"""
import csv
from pathlib import Path

def load_csv(path: str) -> list:
    """
    Parses the CSV into a list of dicts.
    """
    path = Path(path)
    records = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))
            if len(records) >= 500:
                break

    return records