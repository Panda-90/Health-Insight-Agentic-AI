"""
app.py
Entry point — LangGraph diye pura Agentic pipeline run kore,
Critic-er score onujayi self-improvement loop shoho.
"""
import sys
import json
from graph.build_graph import build_graph

# Set default console encoding to UTF-8 to prevent UnicodeEncodeError on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    app = build_graph()

    # Existing graph execution
    result = app.invoke({
        "dataset_path": "data/ai_student_impact_dataset (1).csv",
        "iteration": 0,
    })
    
    print("\n" + "="*50)
    print("Graph Execution Complete")
    print(f"Final Score: {result.get('critic_score')}/10")
    print(f"Verdict: {result.get('critic_verdict')}")
    print("="*50 + "\n")

    # Generate Reports
    from utils.report_generator import ReportGenerator
    import time
    
    timestamp = int(time.time())
    generator = ReportGenerator(result)
    generator.generate_all(f"reports/report_{timestamp}")
    
    print(f"\n✅ All reports generated successfully in the 'reports' folder.")

    print("\n" + "=" * 50)
    print("--- Analysis Result ---")
    print(json.dumps(result["analysis_result"], indent=2, default=str))

    print("\n--- Final Insights ---")
    print(result["insights"])

    print("\n--- Final Recommendations ---")
    print(result["recommendations"])

    print(f"\n--- Critic Verdict: {result['critic_verdict']} "
          f"(Score: {result['critic_score']}/10, "
          f"Iterations used: {result['iteration']}) ---")


if __name__ == "__main__":
    main()