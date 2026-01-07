import fitz  # PyMuPDF
import csv
import os

def get_pdf_path():
    """Prompt user to input a PDF file path and clean it."""
    path = input("Enter the path to your PDF file: ").strip().strip('"').strip("'")
    return path

def pdf_to_csv(pdf_path, csv_path):
    # Ensure output directory exists
    out_dir = os.path.dirname(csv_path)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir)
    doc = fitz.open(pdf_path)
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Page', 'Text'])  # Header
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text()
            for line in text.splitlines():
                line = line.strip()
                if line:  # Only write non-empty lines
                    writer.writerow([page_num, line])

if __name__ == "__main__":
    pdf_path = get_pdf_path()
    csv_path = os.path.join(os.path.dirname(__file__), "csv.txt")
    pdf_to_csv(pdf_path, csv_path)
    print(f"Conversion complete. Output saved to {csv_path}")