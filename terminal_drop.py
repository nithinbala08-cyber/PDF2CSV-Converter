#!/usr/bin/env python3
"""Terminal-based drag-and-drop for PDF conversion.

Run this script and paste the path to your PDF file (or drag-drop into terminal).
"""
from __future__ import annotations

import sys
import logging
from pathlib import Path

# Add workspace to path
WORKSPACE_DIR = Path(__file__).parent
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

from pdf2csv.full_extractor import extract_all_content
from pdf2csv.formula_extractor import extract_formulas_advanced

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)
logger = logging.getLogger(__name__)


def print_banner():
    """Print welcome banner."""
    print("\n" + "="*60)
    print("PDF to CSV Converter - Terminal Mode")
    print("="*60)
    print("\n PROGRAM IS RUNNING!")
    print(" Look at the TERMINAL panel below (if not visible)\n")
    print(" Drag & Drop a PDF file here (or paste the path)")
    print("   Then press Enter to convert\n")
    print(" Tip: In macOS Finder, drag a file into this terminal")
    print("   The path will appear automatically!\n")
    print("Type 'quit' or 'exit' to stop\n")


def clean_path(path_input: str) -> str:
    """Clean up the input path (remove quotes, spaces, etc)."""
    path = path_input.strip()
    
    # Remove quotes if present
    if path.startswith('"') and path.endswith('"'):
        path = path[1:-1]
    if path.startswith("'") and path.endswith("'"):
        path = path[1:-1]
    
    # Handle escaped spaces (from terminal drag-drop)
    path = path.replace("\\ ", " ")
    
    return path


def process_pdf(pdf_path: Path, output_dir: Path) -> bool:
    """Process a PDF file. Returns True if successful."""
    try:
        print(f"\n⏳ Processing: {pdf_path.name}")
        print("-" * 60)
        
        # Run full extraction
        print("📊 Extracting tables and content...")
        extract_all_content(pdf_path, output_dir)
        
        # Run formula extraction
        print("🔢 Extracting formulas...")
        formulas = extract_formulas_advanced(pdf_path, output_dir)
        
        # Success
        output_folder = output_dir / f"{pdf_path.stem}_output"
        print("-" * 60)
        print(f"✅ Success! Extracted {len(formulas)} formulas")
        print(f"\n📁 Output saved to:")
        print(f"   {output_folder}")
        print(f"\n📄 Files created:")
        print(f"   • {pdf_path.stem}-table-*.csv (data tables)")
        print(f"   • {pdf_path.stem}-formulas.csv (mathematical formulas)")
        print(f"   • {pdf_path.stem}-full-content.md (complete document)")
        print(f"   • {pdf_path.stem}-content-summary.csv (overview)")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        logger.error(f"Failed to process {pdf_path.name}", exc_info=True)
        return False


def main():
    """Main interactive loop."""
    # Setup
    output_dir = WORKSPACE_DIR / "cvs.output"
    output_dir.mkdir(exist_ok=True)
    
    print_banner()
    
    # Interactive loop
    while True:
        try:
            # Get input
            user_input = input("📄 PDF path: ").strip()
            
            # Check for quit
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!\n")
                break
            
            # Skip empty input
            if not user_input:
                continue
            
            # Clean and validate path
            clean_input = clean_path(user_input)
            pdf_path = Path(clean_input).expanduser()
            
            if not pdf_path.exists():
                print(f"❌ File not found: {pdf_path}")
                print("   Try dragging the file into this terminal\n")
                continue
            
            if pdf_path.suffix.lower() != '.pdf':
                print(f"❌ Not a PDF file: {pdf_path.name}\n")
                continue
            
            # Process the PDF
            success = process_pdf(pdf_path, output_dir)
            
            if success:
                print("\n" + "="*60)
                print("Ready for another PDF! (or type 'quit' to exit)")
                print("="*60 + "\n")
            else:
                print("\n⚠️  Ready to try another PDF\n")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!\n")
            break
        except EOFError:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {str(e)}\n")
            logger.error("Unexpected error", exc_info=True)


if __name__ == "__main__":
    main()
