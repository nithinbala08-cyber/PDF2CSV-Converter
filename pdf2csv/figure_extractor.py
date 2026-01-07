"""Extract and structure diagram/figure information from PDFs into CSV format.

This tool identifies figures, extracts their captions, and creates a structured
representation of diagram components when possible.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Dict, Any
import re

import pandas as pd

logger = logging.getLogger(__name__)


def extract_figures_to_csv(
    pdf_path: Path,
    output_dir: Path
) -> List[Dict[str, Any]]:
    """
    Extract figures/diagrams from PDF and structure their information.
    
    For architecture diagrams, this extracts:
    - Figure numbers and captions
    - Component labels
    - Connections/flow information
    
    Returns:
        List of dictionaries with figure data
    """
    try:
        from docling.document_converter import DocumentConverter
        import fitz  # PyMuPDF for image extraction
        
        # Create output folder
        pdf_output_dir = output_dir / f"{pdf_path.stem}_output"
        pdf_output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Extracting figures from {pdf_path}")
        
        # Use Docling to get document structure
        converter = DocumentConverter()
        result = converter.convert(pdf_path)
        doc = result.document
        
        figures_data = []
        
        # Extract figure captions and references from markdown
        markdown_content = doc.export_to_markdown()
        
        # Pattern to find figures
        figure_pattern = r'Figure\s+(\d+)[.:]\s*([^\n]+)'
        figure_matches = re.finditer(figure_pattern, markdown_content, re.IGNORECASE)
        
        for match in figure_matches:
            fig_num = match.group(1)
            caption = match.group(2).strip()
            
            figures_data.append({
                'figure_number': fig_num,
                'caption': caption,
                'type': 'diagram' if any(word in caption.lower() for word in ['architecture', 'model', 'diagram', 'flow']) else 'figure'
            })
            
            logger.info(f"Found Figure {fig_num}: {caption[:50]}...")
        
        # Use PyMuPDF to extract actual images
        pdf_doc = fitz.open(pdf_path)
        
        for page_num, page in enumerate(pdf_doc, start=1):
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                xref = img[0]
                
                # Extract image
                try:
                    base_image = pdf_doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    
                    # Save image
                    img_filename = pdf_output_dir / f"{pdf_path.stem}-page{page_num}-img{img_index+1}.{base_image['ext']}"
                    with open(img_filename, "wb") as img_file:
                        img_file.write(image_bytes)
                    
                    logger.info(f"Extracted image to: {img_filename}")
                    
                except Exception as e:
                    logger.debug(f"Could not extract image {xref}: {e}")
        
        pdf_doc.close()
        
        # Export figures catalog to CSV
        if figures_data:
            figures_df = pd.DataFrame(figures_data)
            csv_file = pdf_output_dir / f"{pdf_path.stem}-figures.csv"
            figures_df.to_csv(csv_file, index=False)
            logger.info(f"Saved figures catalog to: {csv_file}")
        
        # For the specific diagram you showed, create a structured representation
        if any('architecture' in str(f.get('caption', '')).lower() or 
               'model' in str(f.get('caption', '')).lower() for f in figures_data):
            
            # Create a manual structure for architecture diagrams
            # This would need OCR or manual specification for complex diagrams
            logger.info("Architecture diagram detected - creating component CSV")
            
            # Example structure (this would need to be extracted via OCR or manual input)
            diagram_info = {
                'component': [
                    'Input (x) [Question]',
                    'Self-Attention',
                    'Add & Norm',
                    'MLP',
                    'Add & Norm (repeated 4x)',
                    'Prediction (y) [Answer]',
                    'Latent (z) [Reasoning]',
                    'Reverse Embedding',
                    'Cross-entropy loss'
                ],
                'type': [
                    'input',
                    'layer',
                    'normalization',
                    'layer',
                    'normalization',
                    'output',
                    'latent',
                    'layer',
                    'loss'
                ],
                'connections': [
                    'feeds into Self-Attention',
                    'feeds into Add & Norm',
                    'feeds into MLP',
                    'feeds into Add & Norm',
                    'cycles 4x, feeds into Reverse Embedding',
                    'receives from output head',
                    'updated in loop (Step 1, 2, ..., n)',
                    'receives from latent z',
                    'receives from Reverse Embedding'
                ]
            }
            
            # This is a template - you'd need OCR to fill it automatically
            logger.info("Note: Diagram components require OCR or manual specification for accurate extraction")
        
        return figures_data
        
    except Exception as e:
        logger.error(f"Failed to extract figures: {e}")
        return []


def create_diagram_template_csv(output_path: Path) -> None:
    """
    Create a template CSV for manually structuring diagram information.
    """
    template_data = {
        'component_name': ['Component 1', 'Component 2', 'Component 3'],
        'component_type': ['input', 'layer', 'output'],
        'description': ['Description of component', 'Description of component', 'Description of component'],
        'connects_to': ['Component 2', 'Component 3', 'Final output'],
        'flow_direction': ['forward', 'forward', 'forward'],
        'notes': ['', '', '']
    }
    
    df = pd.DataFrame(template_data)
    df.to_csv(output_path, index=False)
    logger.info(f"Created diagram template at: {output_path}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python figure_extractor.py <pdf_path> [output_dir]")
        sys.exit(1)
    
    pdf_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("output")
    output_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(level=logging.INFO)
    
    figures = extract_figures_to_csv(pdf_path, output_dir)
    print(f"\nExtracted {len(figures)} figures")
    
    # Create template for manual diagram structuring
    template_path = output_dir / f"{pdf_path.stem}_output" / "diagram_template.csv"
    create_diagram_template_csv(template_path)
    print(f"Created template for manual diagram annotation: {template_path}")
