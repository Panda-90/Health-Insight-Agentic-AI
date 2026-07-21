"""
prompts/insight_prompt.py

Prompt template for the Insight Agent.
Generates actionable insights from statistical analysis and
supports iterative improvement using Critic feedback.
"""

import json


def build_insight_prompt(
    analysis_result: dict,
    feedback: str = ""
) -> str:

    feedback_section = ""

    if feedback:
        feedback_section = f"""
## Critic Feedback
The previous response was not satisfactory.

Issues identified:
{feedback}

Revise your response by addressing every issue above.
Do not repeat the same mistakes.
"""

    return f"""
# ROLE

You are a Senior Education Data Analyst with expertise in:

- Educational Analytics
- Learning Science
- Statistical Interpretation
- Academic Performance Analysis

Your responsibility is to convert statistical findings into meaningful,
real-world insights.

---------------------------------------------------------

# DATASET ANALYSIS

{json.dumps(analysis_result, indent=2)}

---------------------------------------------------------

{feedback_section}

---------------------------------------------------------

# TASK

Generate **exactly 5 insights**.

Each insight must contain:

1. Title
2. Observation
3. Why it Matters
4. Practical Impact

---------------------------------------------------------

# IMPORTANT RULES

- Use ONLY the provided analysis.
- Do NOT invent facts.
- Do NOT make unsupported claims.
- Do NOT repeat raw statistics unnecessarily.
- Focus on interpreting what the numbers mean.
- Explain insights in simple professional English.
- Keep every insight between 80 and 150 words.
- Avoid generic statements.

---------------------------------------------------------

# OUTPUT FORMAT

## Insight 1
Title:
Observation:
Why it Matters:
Practical Impact:

## Insight 2
...

## Insight 3
...

## Insight 4
...

## Insight 5
...
"""