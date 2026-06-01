from jinja2 import Template
from weasyprint import HTML
import os

def generate_pdf_report(data: dict, output_path: str):
    template_str = """
    <html>
    <head>
        <style>
            body { font-family: Arial, sans-serif; }
            h1 { color: #2c3e50; }
            .metric { margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>Business Assistant Usage Report</h1>
        <div class="metric"><strong>Total Dialogs:</strong> {{ total_dialogs }}</div>
        <div class="metric"><strong>Average Latency:</strong> {{ avg_latency }}s</div>
        <div class="metric"><strong>User Feedback Score:</strong> {{ feedback_score }}</div>
        <hr>
        <p>Generated on: {{ date }}</p>
    </body>
    </html>
    """
    template = Template(template_str)
    html_out = template.render(data)
    HTML(string=html_out).write_pdf(output_path)
