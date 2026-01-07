#!/usr/bin/env python3
"""Main runner script for PDF to CSV conversion with formula extraction.

This script provides a unified interface to run PDF conversion with:
- Table extraction to CSV
- Formula extraction to CSV
- Full content extraction to Markdown

Usage:
    python run_converter.py                    # Opens file picker
    python run_converter.py <pdf_file>         # Convert specific file
    python run_converter.py <pdf_file> --formulas-only  # Extract only formulas
"""
from __future__ import annotations

import sys
import logging
from pathlib import Path

# Add workspace to path so we can import pdf2csv modules
WORKSPACE_DIR = Path(__file__).parent
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def pick_file() -> Path | None:
    """Open a file picker dialog to select a PDF."""
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        root.destroy()
        
        if path:
            return Path(path)
        return None
    except Exception as e:
        logger.error(f"Failed to open file picker: {e}")
        # Fallback to console input
        print("\nEnter the path to your PDF file:")
        path = input().strip()
        if path:
            return Path(path)
        return None


def run_full_extraction(pdf_path: Path, output_dir: Path) -> None:
    """Run full content extraction including tables, text, and formulas."""
    try:
        # Import the extractor
        sys.path.insert(0, str(Path(__file__).parent))
        from pdf2csv.full_extractor import extract_all_content
        
        logger.info(f"Running full extraction on: {pdf_path.name}")
        extract_all_content(pdf_path, output_dir)
        logger.info(f"✓ Full extraction complete! Check: {output_dir}")
        
    except ImportError as e:
        logger.error(f"Failed to import extractor: {e}")
        logger.error("Make sure docling is installed: pip install docling")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        sys.exit(1)


def run_formula_extraction(pdf_path: Path, output_dir: Path) -> None:
    """Run formula extraction only."""
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from pdf2csv.formula_extractor import extract_formulas_advanced
        
        logger.info(f"Running formula extraction on: {pdf_path.name}")
        formulas = extract_formulas_advanced(pdf_path, output_dir)
        logger.info(f"✓ Extracted {len(formulas)} formulas! Check: {output_dir}")
        
    except ImportError as e:
        logger.error(f"Failed to import formula extractor: {e}")
        logger.error("Make sure PyMuPDF is installed: pip install PyMuPDF")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Formula extraction failed: {e}")
        sys.exit(1)


def main() -> None:
    """Main entry point."""
    # Parse arguments
    formulas_only = "--formulas-only" in sys.argv
    
    # Get PDF path
    if len(sys.argv) >= 2 and not sys.argv[1].startswith("--"):
        pdf_path = Path(sys.argv[1])
    else:
        print("No PDF file specified. Opening file picker...")
        pdf_path = pick_file()
        if not pdf_path:
            print("No file selected. Exiting.")
            sys.exit(0)
    
    # Validate PDF path
    if not pdf_path.exists():
        logger.error(f"File not found: {pdf_path}")
        sys.exit(1)
    
    if not pdf_path.suffix.lower() == ".pdf":
        logger.error(f"Not a PDF file: {pdf_path}")
        sys.exit(1)
    
    # Setup output directory
    output_dir = Path(__file__).parent / "cvs.output"
    output_dir.mkdir(exist_ok=True)
    
    # Run extraction
    if formulas_only:
        run_formula_extraction(pdf_path, output_dir)
    else:
        run_full_extraction(pdf_path, output_dir)
        # Also run formula extraction
        print("\nNow extracting formulas...")
        run_formula_extraction(pdf_path, output_dir)
    
    pdf_folder = output_dir / f"{pdf_path.stem}_output"
    print(f"\n✓ All done! Output saved to: {pdf_folder}")
    print(f"\nFiles created in {pdf_folder}:")
    print(f"  - {pdf_path.stem}-table-*.csv (data tables)")
    print(f"  - {pdf_path.stem}-formulas.csv (mathematical formulas)")
    print(f"  - {pdf_path.stem}-full-content.md (complete document)")
    print(f"  - {pdf_path.stem}-content-summary.csv (overview)")


if __name__ == "__main__":
    main()
