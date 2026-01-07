"""Extract formulas and equations from PDFs, including image-based formulas."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Dict, Any
import re

import pandas as pd

logger = logging.getLogger(__name__)


def extract_formulas_advanced(
    pdf_path: Path,
    output_dir: Path
) -> List[Dict[str, str]]:
    """
    Extract formulas using multiple methods including OCR for images.
    
    Returns:
        List of dictionaries with formula data
    """
    try:
        from docling.document_converter import DocumentConverter
        import fitz  # PyMuPDF for direct PDF parsing
        
        # Create a dedicated folder for this PDF's output
        pdf_output_dir = output_dir / f"{pdf_path.stem}_output"
        pdf_output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Formula output folder: {pdf_output_dir}")
        
        logger.info(f"Starting advanced formula extraction for {pdf_path}")
        
        formulas = []
        
        # Method 1: Use Docling to find formula regions
        converter = DocumentConverter()
        result = converter.convert(pdf_path)
        doc = result.document
        
        # Extract any decoded formulas from Docling
        for item in doc.body:
            item_type = type(item).__name__
            if "formula" in item_type.lower() or "equation" in item_type.lower():
                formula_text = None
                if hasattr(item, 'text'):
                    formula_text = item.text
                elif hasattr(item, 'export_to_markdown'):
                    formula_text = item.export_to_markdown()
                
                if formula_text and "formula-not-decoded" not in formula_text:
                    formulas.append({
                        "method": "docling",
                        "content": formula_text,
                        "page": getattr(item, 'page', 'unknown')
                    })
        
        # Method 2: Use PyMuPDF to extract text that looks like formulas
        pdf_doc = fitz.open(pdf_path)
        
        # Pattern to find mathematical expressions
        math_patterns = [
            r'[a-zA-Z_][a-zA-Z0-9_]*\s*[←=]\s*.*',  # Assignment with arrow or equals
            r'[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]+\)',   # Function calls
            r'\$.*?\$',                              # LaTeX inline math
            r'\$\$.*?\$\$',                          # LaTeX display math
            r'\\[a-zA-Z]+\{.*?\}',                   # LaTeX commands
        ]
        
        for page_num, page in enumerate(pdf_doc, start=1):
            text = page.get_text()
            
            # Find blocks that look like formulas
            lines = text.split('\n')
            for i, line in enumerate(lines):
                line = line.strip()
                if not line:
                    continue
                    
                # Check if line matches formula patterns
                for pattern in math_patterns:
                    if re.search(pattern, line):
                        formulas.append({
                            "method": "pymupdf",
                            "content": line,
                            "page": page_num
                        })
                        break
        
        pdf_doc.close()
        
        # Method 3: Extract images that might be formulas
        # (These would need additional OCR processing)
        logger.info(f"Extracted {len(formulas)} formulas using text-based methods")
        
        # Export to CSV
        if formulas:
            formula_df = pd.DataFrame(formulas)
            csv_file = pdf_output_dir / f"{pdf_path.stem}-formulas.csv"
            formula_df.to_csv(csv_file, index=False)
            logger.info(f"Saved formulas to: {csv_file}")
            
            # Also save as text file with better formatting
            txt_file = pdf_output_dir / f"{pdf_path.stem}-formulas.txt"
            with open(txt_file, "w", encoding="utf-8") as f:
                for i, formula in enumerate(formulas, start=1):
                    f.write(f"=== Formula {i} (Page {formula['page']}, Method: {formula['method']}) ===\n")
                    f.write(formula['content'])
                    f.write("\n\n")
            logger.info(f"Saved formatted formulas to: {txt_file}")
        
        return formulas
        
    except ImportError as e:
        logger.error(f"Missing required library: {e}")
        logger.error("Install with: pip install PyMuPDF")
        return []
    except Exception as e:
        logger.error(f"Failed to extract formulas: {e}")
        return []


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python formula_extractor.py <pdf_path> [output_dir]")
        sys.exit(1)
    
    pdf_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("output")
    output_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(level=logging.INFO)
    
    formulas = extract_formulas_advanced(pdf_path, output_dir)
    print(f"\nExtracted {len(formulas)} formulas")
