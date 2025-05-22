import json
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
from pathlib import Path

# Corrected folder paths
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "json" / "benchmark_logs.json"
CHART_FILE = BASE_DIR / "pdf_reports" / "performance_comparison.png"
PDF_REPORT_FILE = BASE_DIR / "pdf_reports" / "speed_report.pdf"

# List of search modes to be used
ALGORITHMS = ["regex_search", "indexed_search", "kmp_search", "linear_search", "rabin_karp"]

def load_benchmark_results(log_file=LOG_FILE):
    """Load the benchmark results from the JSON log file."""
    with open(log_file, "r") as f:
        return json.load(f)

def generate_chart(results):
    """Generate a chart comparing the performance of the algorithms."""
    modes = [result["mode"] for result in results]
    durations = [result["average_duration_sec"] for result in results]

    plt.figure(figsize=(10, 6))
    plt.barh(modes, durations, color="royalblue")
    plt.xlabel("Time (seconds)")
    plt.title("Benchmarking Results: Algorithm Performance")
    plt.tight_layout()

    # Ensure the pdf_reports directory exists
    pdf_reports_dir = BASE_DIR / "pdf_reports"
    pdf_reports_dir.mkdir(parents=True, exist_ok=True)
    plt.savefig(CHART_FILE)
    print(f"Chart saved as {CHART_FILE}")

def create_pdf_report(performance_table_sorted):
    """Generate a PDF report containing the performance table and chart."""
    class PDF(FPDF):
        def header(self):
            self.set_font('Arial', 'B', 16)
            self.cell(200, 10, 'Performance Comparison of File Search Algorithms', ln=True, align='C')

        def chapter_title(self, title):
            self.set_font('Arial', 'B', 12)
            self.cell(200, 10, title, ln=True, align='L')
            self.ln(4)

        def chapter_body(self, body):
            self.set_font('Arial', '', 12)
            self.multi_cell(0, 10, body)
            self.ln()

        def table(self, data):
            self.set_font('Arial', 'B', 10)
            header = data.columns
            self.cell(40, 10, header[0], border=1)
            self.cell(60, 10, header[1], border=1)
            self.cell(40, 10, header[2], border=1)
            self.cell(50, 10, header[3], border=1)
            self.ln()

            self.set_font('Arial', '', 10)
            for i, row in data.iterrows():
                self.cell(40, 10, row['mode'], border=1)
                self.cell(60, 10, str(row['average_duration_sec']), border=1)
                self.cell(40, 10, str(row['file_size_bytes']), border=1)
                self.cell(50, 10, str(row['line_count']), border=1)
                self.ln()

    # Create the PDF
    pdf = PDF()
    pdf.add_page()

    # Add the table to the PDF
    pdf.chapter_title('File-Search Algorithm Performance Table')
    pdf.table(performance_table_sorted)

    # Add the chart image (convert Path object to string)
    pdf.chapter_title('Performance Chart')
    pdf.image(str(CHART_FILE), x=10, y=pdf.get_y(), w=190)

    # Output the PDF to a file
    pdf.output(PDF_REPORT_FILE)
    print(f"PDF Report saved as {PDF_REPORT_FILE}")

def main():
    # Load benchmark data from file
    results = load_benchmark_results()

    # Convert the results to a DataFrame
    df = pd.DataFrame(results)

    # Step 1: Create a table comparing performance of algorithms
    performance_table = df[['mode', 'average_duration_sec', 'file_size_bytes', 'line_count']]
    performance_table_sorted = performance_table.sort_values(by='average_duration_sec', ascending=True)

    # Step 2: Plot a chart comparing the algorithms
    plt.figure(figsize=(10, 6))
    for mode in df['mode'].unique():
        mode_data = df[df['mode'] == mode]
        plt.plot(mode_data['line_count'], mode_data['average_duration_sec'], label=mode, marker='o')

    plt.title('Performance Comparison of File Search Algorithms')
    plt.xlabel('Number of Lines in File')
    plt.ylabel('Average Duration (seconds)')
    plt.legend(title="Algorithms")
    plt.grid(True)
    plt.tight_layout()

    # Save the plot
    plt.savefig(CHART_FILE)
    print(f"Chart saved as {CHART_FILE}")

    # Generate the PDF report
    create_pdf_report(performance_table_sorted)

if __name__ == "__main__":
    main()
