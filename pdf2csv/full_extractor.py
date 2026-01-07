"""Enhanced PDF extractor that extracts tables, text, equations,         # Extract tables
        for table_ix, table in enumerate(result.document.tables, start=1):
            try:
                df = table.export_to_dataframe()
                output_data["tables"].append(df)
                
                # Save table as CSV in the PDF-specific folder
                table_filename = pdf_output_dir / f"{pdf_path.stem}-table-{table_ix}.csv"
                df.to_csv(table_filename, index=False)
                logger.info(f"Saved CSV table #{table_ix} to: {table_filename}")
                
            except Exception as e:
                logger.warning(f"Failed to export table {table_ix}: {e}")ks."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Dict, Any
import re

import pandas as pd

logger = logging.getLogger(__name__)


def extract_all_content(
    pdf_path: Path,
    output_dir: Path,
    format: str = "csv",
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Extract tables, text, code blocks, and equations from a PDF.
    
    Returns:
        Dictionary containing:
        - tables: List of DataFrames
        - text_blocks: List of text paragraphs
        - code_blocks: List of code/pseudocode blocks
        - equations: List of equations
        - metadata: Document metadata
    """
    try:
        from docling.document_converter import DocumentConverter, PdfFormatOption
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import PdfPipelineOptions
        
        # Create a dedicated folder for this PDF's output
        pdf_output_dir = output_dir / f"{pdf_path.stem}_output"
        pdf_output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Output folder: {pdf_output_dir}")
        
        logger.info(f"Starting full content extraction for {pdf_path}")
        
        # Configure pipeline to extract formulas with OCR
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = True
        pipeline_options.do_table_structure = True
        
        # Initialize converter with OCR enabled
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )
        
        # Convert the document
        result = converter.convert(pdf_path)
        
        output_data = {
            "tables": [],
            "text_blocks": [],
            "code_blocks": [],
            "equations": [],
            "metadata": {}
        }
        
        # Extract tables
        for table_ix, table in enumerate(result.document.tables, start=1):
            try:
                df = table.export_to_dataframe()
                output_data["tables"].append(df)
                
                # Save table as CSV in the PDF-specific folder
                table_filename = pdf_output_dir / f"{pdf_path.stem}-table-{table_ix}.csv"
                df.to_csv(table_filename, index=False)
                logger.info(f"Saved CSV table #{table_ix} to: {table_filename}")
                
            except Exception as e:
                logger.warning(f"Failed to export table {table_ix}: {e}")
        
        # Extract text content
        doc = result.document
        
        # Iterate through all document items
        for item in doc.body:
            item_type = type(item).__name__
            
            if item_type == "TextItem" or item_type == "Paragraph":
                # Regular text paragraph
                text = item.export_to_markdown() if hasattr(item, 'export_to_markdown') else str(item)
                if text and text.strip():
                    output_data["text_blocks"].append({
                        "type": "paragraph",
                        "content": text.strip()
                    })
            
            elif item_type == "CodeItem" or "code" in item_type.lower():
                # Code or pseudocode block
                text = item.export_to_markdown() if hasattr(item, 'export_to_markdown') else str(item)
                if text and text.strip():
                    output_data["code_blocks"].append({
                        "type": "code",
                        "content": text.strip()
                    })
            
            elif "formula" in item_type.lower() or "equation" in item_type.lower():
                # Mathematical equation - try multiple extraction methods
                text = None
                
                # Method 1: Try to get LaTeX representation
                if hasattr(item, 'latex'):
                    text = item.latex
                # Method 2: Try export_to_markdown
                elif hasattr(item, 'export_to_markdown'):
                    text = item.export_to_markdown()
                # Method 3: Try text attribute
                elif hasattr(item, 'text'):
                    text = item.text
                # Method 4: Get the actual content/prov
                elif hasattr(item, 'prov'):
                    # Extract from provenance data
                    for prov_item in item.prov:
                        if hasattr(prov_item, 'text'):
                            text = prov_item.text
                            break
                # Method 5: String representation
                if not text:
                    text = str(item)
                
                if text and text.strip() and "formula-not-decoded" not in text:
                    output_data["equations"].append({
                        "type": "equation",
                        "content": text.strip()
                    })
        
        # Also extract formulas directly from the markdown
        markdown_content = doc.export_to_markdown()
        
        # Find formulas that might be embedded as special markers
        formula_pattern = r'<!--\s*formula-not-decoded\s*-->'
        if re.search(formula_pattern, markdown_content):
            logger.warning("Some formulas could not be decoded - attempting OCR extraction")
            
            # Try to extract from page images
            try:
                for page_ix, page in enumerate(result.pages, start=1):
                    if hasattr(page, 'image'):
                        logger.info(f"Found page {page_ix} image - formulas may be in visual content")
            except Exception as e:
                logger.debug(f"Could not access page images: {e}")
        
        # Export full markdown
        markdown_content = doc.export_to_markdown()
        markdown_file = pdf_output_dir / f"{pdf_path.stem}-full-content.md"
        markdown_file.write_text(markdown_content, encoding="utf-8")
        logger.info(f"Saved full markdown to: {markdown_file}")
        
        # Export text blocks to separate file
        if output_data["text_blocks"]:
            text_file = pdf_output_dir / f"{pdf_path.stem}-text-blocks.txt"
            with open(text_file, "w", encoding="utf-8") as f:
                for i, block in enumerate(output_data["text_blocks"], start=1):
                    f.write(f"=== Text Block {i} ===\n")
                    f.write(block["content"])
                    f.write("\n\n")
            logger.info(f"Saved {len(output_data['text_blocks'])} text blocks to: {text_file}")
        
        # Export code blocks to separate file
        if output_data["code_blocks"]:
            code_file = pdf_output_dir / f"{pdf_path.stem}-code-blocks.txt"
            with open(code_file, "w", encoding="utf-8") as f:
                for i, block in enumerate(output_data["code_blocks"], start=1):
                    f.write(f"=== Code Block {i} ===\n")
                    f.write(block["content"])
                    f.write("\n\n")
            logger.info(f"Saved {len(output_data['code_blocks'])} code blocks to: {code_file}")
        
        # Export equations to separate file
        if output_data["equations"]:
            eq_file = pdf_output_dir / f"{pdf_path.stem}-equations.txt"
            with open(eq_file, "w", encoding="utf-8") as f:
                for i, eq in enumerate(output_data["equations"], start=1):
                    f.write(f"=== Equation {i} ===\n")
                    f.write(eq["content"])
                    f.write("\n\n")
            logger.info(f"Saved {len(output_data['equations'])} equations to: {eq_file}")
            
            # Also export equations to CSV
            eq_csv_file = pdf_output_dir / f"{pdf_path.stem}-equations.csv"
            eq_df = pd.DataFrame([
                {"equation_number": i, "content": eq["content"]}
                for i, eq in enumerate(output_data["equations"], start=1)
            ])
            eq_df.to_csv(eq_csv_file, index=False)
            logger.info(f"Saved equations CSV to: {eq_csv_file}")
        
        # Create a summary CSV with all content types
        summary_data = []
        
        # Add tables
        for i in range(len(output_data["tables"])):
            summary_data.append({
                "type": "table",
                "number": i + 1,
                "filename": f"{pdf_path.stem}-table-{i+1}.csv",
                "content_preview": f"Table with {output_data['tables'][i].shape[0]} rows, {output_data['tables'][i].shape[1]} columns"
            })
        
        # Add text blocks
        for i, block in enumerate(output_data["text_blocks"], start=1):
            preview = block["content"][:100].replace("\n", " ")
            summary_data.append({
                "type": "text",
                "number": i,
                "filename": f"{pdf_path.stem}-text-blocks.txt",
                "content_preview": preview
            })
        
        # Add code blocks
        for i, block in enumerate(output_data["code_blocks"], start=1):
            preview = block["content"][:100].replace("\n", " ")
            summary_data.append({
                "type": "code",
                "number": i,
                "filename": f"{pdf_path.stem}-code-blocks.txt",
                "content_preview": preview
            })
        
        # Add equations
        for i, eq in enumerate(output_data["equations"], start=1):
            preview = eq["content"][:100].replace("\n", " ")
            summary_data.append({
                "type": "equation",
                "number": i,
                "filename": f"{pdf_path.stem}-equations.csv",
                "content_preview": preview
            })
        
        # Export summary CSV
        summary_df = pd.DataFrame(summary_data)
        summary_file = pdf_output_dir / f"{pdf_path.stem}-content-summary.csv"
        summary_df.to_csv(summary_file, index=False)
        logger.info(f"Saved content summary to: {summary_file}")
        
        # Summary
        logger.info(f"Extraction complete:")
        logger.info(f"  - Tables: {len(output_data['tables'])}")
        logger.info(f"  - Text blocks: {len(output_data['text_blocks'])}")
        logger.info(f"  - Code blocks: {len(output_data['code_blocks'])}")
        logger.info(f"  - Equations: {len(output_data['equations'])}")
        
        return output_data
        
    except Exception as e:
        logger.error(f"Failed to extract content: {e}")
        raise


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python full_extractor.py <pdf_path> [output_dir]")
        sys.exit(1)
    
    pdf_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("output")
    output_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(level=logging.INFO)
    
    extract_all_content(pdf_path, output_dir)
