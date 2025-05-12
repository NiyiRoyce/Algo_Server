import json
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from pathlib import Path

# Corrected folder paths
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "json" / "benchmark_logs.json"
CHART_FILE = BASE_DIR / "pdf_reports" / "performance_chart.png"
PDF_REPORT_FILE = BASE_DIR / "pdf_reports" / "speed_report.pdf"

def load_benchmark_results(log_file=LOG_FILE):
    """Load the benchmark results from the JSON log file."""
    with open(log_file, "r") as f:
        return json.load(f)

def generate_chart(results):
    """Generate a chart comparing the performance of the algorithms."""
    modes = [result["mode"] for result in results]
    durations = [result["duration_sec"] for result in results]

    plt.figure(figsize=(10, 6))
    plt.barh(modes, durations, color="royalblue")
    plt.xlabel("Time (seconds)")
    plt.title("Benchmarking Results: Algorithm Performance")
    plt.tight_layout()
    plt.savefig(CHART_FILE)
    print(f"Chart saved as {CHART_FILE}")

def create_pdf_report(results):
    """Create a PDF report with the benchmarking results and the performance chart."""
    c = canvas.Canvas(str(PDF_REPORT_FILE), pagesize=letter)

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 750, "Speed Report: File Search Algorithms Benchmark")

    # Table header
    c.setFont("Helvetica", 12)
    c.drawString(50, 700, "Mode")
    c.drawString(200, 700, "Duration (s)")
    c.drawString(350, 700, "Original Size (bytes)")
    c.drawString(500, 700, "Result Size (bytes)")
    c.drawString(650, 700, "Compression Ratio")
    y_position = 680

    # Add table rows
    for result in results:
        y_position -= 20
        c.drawString(50, y_position, result["mode"])
        c.drawString(200, y_position, str(result["duration_sec"]))
        c.drawString(350, y_position, str(result["original_size_bytes"]))
        c.drawString(500, y_position, str(result["result_size_bytes"]))
        compression_ratio = result.get("compression_ratio", "N/A")
        c.drawString(650, y_position, str(compression_ratio))

    # Add the chart if it exists
    if CHART_FILE.exists():
        c.drawImage(str(CHART_FILE), 50, 150, width=500, height=300)

    c.save()
    print(f"Report saved as {PDF_REPORT_FILE}")

def main():
    results = load_benchmark_results()
    generate_chart(results)
    create_pdf_report(results)

if __name__ == "__main__":
    main()
