# PDF to CSV Converter with Formula Extraction

Convert PDF files to CSV tables and extract mathematical formulas.

## 🚀 Quick Start - Just Click Play!

### Easiest Way (Recommended)
1. Open `terminal_drop.py` in VS Code
2. Click the **▶️ Play button** in the top-right corner (next to file tabs)
3. Drag & drop a PDF file into the terminal that appears
4. Press Enter and wait for conversion
5. Your files appear in `cvs.output/{pdf-name}_output/`

### Alternative: Use F5
1. Press **F5** (or click Run button)
2. Select **"🎯 Drag & Drop PDF Converter (Terminal)"**
3. Drag PDF into terminal

### Command Line

```bash
# Interactive drag-and-drop mode
.venv/bin/python terminal_drop.py

# Or use the old file picker
.venv/bin/python run_converter.py path/to/file.pdf
```

## Output Files

For each PDF file, the converter creates a **dedicated folder** named `{filename}_output/` containing:

| File | Description |
|------|-------------|
| `{filename}-table-1.csv`, `table-2.csv`, etc. | Extracted data tables |
| `{filename}-formulas.csv` | Mathematical formulas and equations |
| `{filename}-full-content.md` | Complete document in Markdown format |
| `{filename}-content-summary.csv` | Overview of all extracted content |

**Example**: Converting `paper.pdf` creates `cvs.output/paper_output/` with all files inside.

## Project Structure

```
cognitomeAI/
├── run_converter.py          # Main entry point (USE THIS)
├── pdf2csv/
│   ├── full_extractor.py     # Tables + text + equations extractor
│   └── formula_extractor.py  # Formula-specific extractor
├── newpdf2csv/               # Legacy converter module
│   ├── cli.py
│   └── converter.py
├── csv(old)/                 # Old scripts (archived)
│   ├── cvs.py
│   ├── cvs2.py
│   └── run_pdf2csv.py
├── cvs.output/               # All output files go here
├── tools/                    # Automation scripts
│   └── finder_quick_action.sh
└── docs/                     # Documentation
    └── automator_quick_action.md
```

## VS Code Run Configurations

Press **F5** or use the Run menu to select:

1. **Run PDF Converter (Full Extraction)** - Tables + formulas + text (recommended)
2. **Run PDF Converter (Formulas Only)** - Just extract formulas
3. **Run PDF Converter (Old - drag-drop)** - Legacy drag-and-drop interface
4. **Run PDF Converter (Old - run file)** - Legacy file picker

## Examples

### Extract Everything from a PDF
```bash
python run_converter.py research_paper.pdf
```

Output in `cvs.output/research_paper_output/`:
- `research_paper-table-1.csv` through `table-N.csv`
- `research_paper-formulas.csv` (mathematical equations)
- `research_paper-full-content.md` (complete text)
- `research_paper-content-summary.csv` (index)

### Extract Only Formulas
```bash
python run_converter.py paper.pdf --formulas-only
```

Output in `cvs.output/paper_output/`:
- `paper-formulas.csv` (all mathematical notation)
- `paper-formulas.txt` (formatted version)

## Requirements

```bash
pip install docling pandas PyMuPDF
```

Or use the project's virtual environment:
```bash
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows
```

## Features

✅ Extract tables as CSV files  
✅ Extract mathematical formulas (including arrow notation like `x ← f(x)`)  
✅ Extract full document text as Markdown  
✅ Support for complex PDFs with mixed content  
✅ One-click operation via VS Code Run button  
✅ Command-line interface for automation  
✅ Organized output with summary files  

## Troubleshooting

### "No module named 'docling'"
```bash
pip install docling
```

### "No module named 'fitz'" or "No module named 'pymupdf'"
```bash
pip install PyMuPDF
```

### Formulas not extracting properly
Some PDFs have formulas as images. The extractor tries multiple methods:
1. Text-based extraction (works for most PDFs)
2. PyMuPDF pattern matching
3. OCR for image-based formulas

Check the log output for warnings about "formula-not-decoded".

### Output directory not found
The `cvs.output/` directory is created automatically. If you want a different location:
```python
# Edit run_converter.py, line ~120
output_dir = Path("my_custom_output")
```

## Migration from Old Scripts

If you were using the old scripts:

| Old Command | New Command |
|-------------|-------------|
| `python cvs.py input.pdf` | `python run_converter.py input.pdf` |
| `python run_pdf2csv.py` | `python run_converter.py` |
| F5 in VS Code | F5 → Select "Run PDF Converter (Full Extraction)" |

The old scripts are preserved in `csv(old)/` but are no longer maintained.

## Advanced Usage

### From Python Code
```python
from pathlib import Path
from pdf2csv.full_extractor import extract_all_content
from pdf2csv.formula_extractor import extract_formulas_advanced

pdf_path = Path("paper.pdf")
output_dir = Path("output")

# Full extraction
result = extract_all_content(pdf_path, output_dir)
print(f"Extracted {len(result['tables'])} tables")

# Formula extraction
formulas = extract_formulas_advanced(pdf_path, output_dir)
print(f"Extracted {len(formulas)} formulas")
```

### Batch Processing
```bash
# Process all PDFs in a directory
for pdf in *.pdf; do
    python run_converter.py "$pdf"
done
```

## Support

For issues or questions, check:
- `docs/` folder for detailed documentation
- Logs in the console output (shows extraction progress)
- Output summary CSV files for content overview
