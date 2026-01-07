# Path Configuration Summary

## ✅ All Paths Fixed!

After reorganizing files, here's the current structure and path configuration:

## Directory Structure

```
cognitomeAI/                              # Main workspace
├── run_converter.py                      # ✅ NEW: Main entry point (USE THIS!)
├── convert.sh                            # ✅ NEW: Shell wrapper
├── README.md                             # ✅ Updated documentation
├── .vscode/
│   └── launch.json                       # ✅ Fixed: Updated configurations
├── pdf2csv/                              # ✅ Core extractors
│   ├── full_extractor.py                 # Tables + text + formulas
│   └── formula_extractor.py              # Formula extraction only
├── newpdf2csv/                           # Legacy converter module
│   ├── cli.py                            # ✅ Fixed: Updated imports for csv(old)
│   └── converter.py                      # ✅ Fixed: Points to Downloads/pdf2csv-main
├── csv(old)/                             # ✅ Archived old scripts
│   ├── cvs.py
│   ├── cvs2.py
│   └── run_pdf2csv.py
├── cvs.output/                           # All output files
├── tools/                                # Automation scripts
│   └── finder_quick_action.sh            # ✅ Uses correct workspace path
└── docs/                                 # Documentation
    └── automator_quick_action.md         # ✅ Uses correct workspace path

~/Downloads/pdf2csv-main/                 # External dependency (preserved)
└── pdf2csv/
    ├── cli.py
    ├── converter.py                      # Core Docling converter
    ├── helpers.py
    └── picker.py
```

## What Was Fixed

### 1. **newpdf2csv/converter.py**
   - **Before**: `from pdf2csv.converter import convert` (failed - module not in workspace)
   - **After**: Dynamically adds `~/Downloads/pdf2csv-main` to sys.path, then imports
   - **Result**: ✅ Can now use the full Docling converter

### 2. **newpdf2csv/cli.py**
   - **Before**: `from cvs2 import pdf_to_csv` (failed - module not found)
   - **After**: Adds `csv(old)` to sys.path, then imports `cvs2`
   - **Result**: ✅ Text extraction fallback works

### 3. **.vscode/launch.json**
   - **Added**: "Run PDF Converter (Full Extraction)" - uses new `run_converter.py`
   - **Added**: "Run PDF Converter (Formulas Only)" - formula extraction mode
   - **Updated**: Old configurations now reference `csv(old)/run_pdf2csv.py`
   - **Result**: ✅ VS Code Run button works with all modes

### 4. **Created New Files**
   - `run_converter.py` - Unified entry point
   - `convert.sh` - Shell wrapper for terminal
   - `README.md` - Complete documentation
   - `PATH_FIXES.md` - This file!

## How to Use After Fixes

### Method 1: New Unified Converter (Recommended)
```bash
# Full extraction (tables + formulas + markdown)
python run_converter.py my_paper.pdf

# Or use the shell wrapper
./convert.sh my_paper.pdf

# Or just open file picker
python run_converter.py
```

### Method 2: VS Code Run Button
1. Open `run_converter.py`
2. Press **F5** or click **Run**
3. Select "Run PDF Converter (Full Extraction)"
4. Choose your PDF file

### Method 3: Legacy Converter (Still Works)
```bash
# Using Downloads converter directly
cd ~/Downloads/pdf2csv-main
python3 pdf2csv/cli.py /path/to/file.pdf -o output -f csv -v

# Using workspace legacy CLI
python -m newpdf2csv.cli drag-drop
```

## Import Resolution

### For newpdf2csv module:
```python
# converter.py adds Downloads path
downloads_pdf2csv = Path.home() / "Downloads" / "pdf2csv-main"
sys.path.insert(0, str(downloads_pdf2csv))
from pdf2csv.converter import convert  # ✅ Works!
```

### For csv(old) scripts:
```python
# cli.py adds csv(old) path
old_scripts = Path(__file__).resolve().parents[1] / "csv(old)"
sys.path.insert(0, str(old_scripts))
import cvs2  # ✅ Works!
```

### For new extractors:
```python
# run_converter.py adds workspace to path
sys.path.insert(0, str(Path(__file__).parent))
from pdf2csv.full_extractor import extract_all_content  # ✅ Works!
```

## Path Dependencies

| Component | Depends On | Path Method |
|-----------|-----------|-------------|
| `run_converter.py` | `pdf2csv/full_extractor.py`, `pdf2csv/formula_extractor.py` | Relative (same workspace) |
| `newpdf2csv/converter.py` | `~/Downloads/pdf2csv-main/pdf2csv/converter.py` | Absolute (dynamic sys.path) |
| `newpdf2csv/cli.py` | `csv(old)/cvs2.py` | Relative (dynamic sys.path) |
| `pdf2csv/full_extractor.py` | `docling`, `pandas` | pip packages |
| `pdf2csv/formula_extractor.py` | `docling`, `PyMuPDF` | pip packages |

## Output Paths

All outputs go to: `cognitomeAI/cvs.output/`

Files created for each PDF:
- `{name}-table-1.csv`, `table-2.csv`, ... (extracted tables)
- `{name}-formulas.csv` (mathematical formulas)
- `{name}-full-content.md` (complete document markdown)
- `{name}-content-summary.csv` (index of all content)

## Testing Verification

✅ Tested `run_converter.py` on `pdftest3.pdf`:
- Extracted 5 tables
- Extracted 199 formulas (including `x ← f(x)` notation)
- Created full markdown document
- All files saved successfully

## Environment Setup

```bash
# Ensure you're using the workspace venv
source .venv/bin/activate  # macOS/Linux

# Verify Python
which python  # Should show: .venv/bin/python

# Install dependencies if needed
pip install docling pandas PyMuPDF
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'pdf2csv'"
- **If in newpdf2csv/converter.py**: Check if `~/Downloads/pdf2csv-main` exists
- **If in run_converter.py**: Check if `pdf2csv/` folder exists in workspace

### "ModuleNotFoundError: No module named 'cvs2'"
- Check if `csv(old)/cvs2.py` exists
- The cli.py should auto-add it to path

### "No such file or directory: run_pdf2csv.py"
- Old file moved to `csv(old)/run_pdf2csv.py`
- Use new `run_converter.py` instead
- Or update launch.json path to `csv(old)/run_pdf2csv.py`

## Migration Checklist

- [x] Move old scripts to `csv(old)/`
- [x] Create new unified `run_converter.py`
- [x] Update `newpdf2csv/converter.py` to find Downloads converter
- [x] Update `newpdf2csv/cli.py` to find csv(old) scripts
- [x] Update `.vscode/launch.json` with new configurations
- [x] Create `convert.sh` shell wrapper
- [x] Update `README.md` documentation
- [x] Test full extraction pipeline
- [x] Test formula extraction
- [x] Verify VS Code Run button works

## Summary

🎉 **All paths are now fixed!**

**Primary workflow**: Use `run_converter.py` for everything  
**Legacy support**: Old scripts preserved in `csv(old)/` and still work  
**External dependency**: `~/Downloads/pdf2csv-main` preserved and accessible  
**Output location**: Everything goes to `cvs.output/`

No more path errors! 🚀
