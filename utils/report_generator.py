import os
import json
import markdown
from xhtml2pdf import pisa

class ReportGenerator:
    """
    Generates reports in JSON, Markdown, HTML, and PDF formats from the agent state.
    """
    def __init__(self, state: dict):
        self.state = state

    def to_json(self, filepath: str):
        """Exports the entire state as a JSON file."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=4, ensure_ascii=False)
        print(f"[ReportGenerator] JSON saved to {filepath}")

    def get_markdown_content(self) -> str:
        """Helper to generate the markdown string."""
        md = []
        md.append("# Health Insight AI - Final Report")
        md.append("---")
        md.append(f"**Dataset**: `{self.state.get('dataset_path', 'N/A')}`")
        md.append(f"**Total Iterations**: `{self.state.get('iteration', 0)}`")
        
        md.append(f"**Critic Verdict**: `{self.state.get('critic_verdict', 'N/A')}`")
        md.append(f"**Critic Score**: `{self.state.get('critic_score', 'N/A')}/10`")
        if self.state.get('critic_feedback'):
            md.append(f"**Critic Feedback**: {self.state.get('critic_feedback')}")
            
        md.append("---")
        
        if self.state.get("data_summary"):
            md.append("## 1. Data Summary")
            # We assume it's just a raw text summary from the data agent
            md.append("```\n" + str(self.state["data_summary"]) + "\n```")
            
        if self.state.get("analysis_results"):
            md.append("## 2. Analysis Results")
            # Usually a dict of data, let's pretty print it if it's a dict
            results = self.state["analysis_results"]
            if isinstance(results, dict):
                md.append("```json\n" + json.dumps(results, indent=2) + "\n```")
            else:
                md.append("```\n" + str(results) + "\n```")
                
        if self.state.get("insights"):
            md.append("## 3. Insights")
            md.append(self.state["insights"])
            
        if self.state.get("recommendations"):
            md.append("## 4. Recommendations")
            md.append(self.state["recommendations"])

        return "\n\n".join(md)

    def to_markdown(self, filepath: str):
        """Exports the report as a Markdown file."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        content = self.get_markdown_content()
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[ReportGenerator] Markdown saved to {filepath}")

    def get_html_content(self) -> str:
        """Helper to generate the HTML string."""
        md_content = self.get_markdown_content()
        html_body = markdown.markdown(md_content, extensions=['fenced_code', 'tables'])
        
        # Add basic CSS styling
        html_template = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; margin: 40px; color: #333; }}
                h1, h2, h3 {{ color: #2c3e50; }}
                pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; overflow-x: auto; }}
                code {{ font-family: monospace; background: #eee; padding: 2px 4px; border-radius: 3px; }}
                hr {{ border: 0; height: 1px; background: #ddd; margin: 20px 0; }}
            </style>
        </head>
        <body>
            {html_body}
        </body>
        </html>
        """
        return html_template

    def to_html(self, filepath: str):
        """Exports the report as an HTML file."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        content = self.get_html_content()
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[ReportGenerator] HTML saved to {filepath}")

    def to_pdf(self, filepath: str):
        """Exports the report as a PDF file using xhtml2pdf."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        html_content = self.get_html_content()
        
        with open(filepath, "wb") as f:
            pisa_status = pisa.CreatePDF(html_content, dest=f)
            
        if pisa_status.err:
            print(f"[ReportGenerator] Error generating PDF: {pisa_status.err}")
        else:
            print(f"[ReportGenerator] PDF saved to {filepath}")

    def generate_all(self, base_filename: str = "reports/final_report"):
        """Generates all formats."""
        self.to_json(f"{base_filename}.json")
        self.to_markdown(f"{base_filename}.md")
        self.to_html(f"{base_filename}.html")
        self.to_pdf(f"{base_filename}.pdf")
