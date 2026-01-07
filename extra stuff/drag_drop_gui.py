#!/usr/bin/env python3
"""Drag-and-drop GUI for PDF to CSV conversion.

Simple GUI that allows you to drag and drop PDF files for processing.
"""
from __future__ import annotations

import sys
import logging
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
import tkinterdnd2 as tkdnd

# Add workspace to path
WORKSPACE_DIR = Path(__file__).parent
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

from pdf2csv.full_extractor import extract_all_content
from pdf2csv.formula_extractor import extract_formulas_advanced

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PDFDropApp:
    """Drag-and-drop PDF conversion GUI."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PDF to CSV Converter")
        self.root.geometry("600x400")
        self.root.configure(bg="#f0f0f0")
        
        # Main frame
        main_frame = tk.Frame(root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title = tk.Label(
            main_frame,
            text="📄 PDF to CSV Converter",
            font=("Helvetica", 24, "bold"),
            bg="#f0f0f0",
            fg="#333"
        )
        title.pack(pady=(0, 10))
        
        # Drop zone
        self.drop_frame = tk.Frame(
            main_frame,
            bg="#ffffff",
            relief=tk.SOLID,
            borderwidth=2,
            highlightthickness=0
        )
        self.drop_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Drop zone label
        self.drop_label = tk.Label(
            self.drop_frame,
            text="🎯 Drag & Drop PDF Here\n\nor Click to Browse",
            font=("Helvetica", 18),
            bg="#ffffff",
            fg="#666",
            cursor="hand2"
        )
        self.drop_label.pack(expand=True)
        
        # Make drop zone clickable
        self.drop_label.bind("<Button-1>", lambda e: self.browse_file())
        
        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="Ready to convert PDFs",
            font=("Helvetica", 11),
            bg="#f0f0f0",
            fg="#666"
        )
        self.status_label.pack(pady=(5, 0))
        
        # Progress bar
        self.progress = ttk.Progressbar(
            main_frame,
            mode='indeterminate',
            length=400
        )
        
        # Setup drag and drop
        self.drop_frame.drop_target_register(tkdnd.DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.on_drop)
        self.drop_frame.dnd_bind('<<DragEnter>>', self.on_drag_enter)
        self.drop_frame.dnd_bind('<<DragLeave>>', self.on_drag_leave)
        
        # Output directory
        self.output_dir = WORKSPACE_DIR / "cvs.output"
        self.output_dir.mkdir(exist_ok=True)
    
    def on_drag_enter(self, event):
        """Visual feedback when dragging over drop zone."""
        self.drop_frame.configure(bg="#e8f4f8", relief=tk.SOLID)
        self.drop_label.configure(
            bg="#e8f4f8",
            text="🎯 Drop PDF Here!",
            fg="#0066cc"
        )
    
    def on_drag_leave(self, event):
        """Reset visual feedback when leaving drop zone."""
        self.drop_frame.configure(bg="#ffffff", relief=tk.SOLID)
        self.drop_label.configure(
            bg="#ffffff",
            text="🎯 Drag & Drop PDF Here\n\nor Click to Browse",
            fg="#666"
        )
    
    def on_drop(self, event):
        """Handle dropped files."""
        # Reset visual
        self.on_drag_leave(event)
        
        # Get file path (tkinterdnd2 returns paths in braces)
        files = self.root.tk.splitlist(event.data)
        
        for file_path in files:
            # Remove braces if present
            file_path = file_path.strip('{}')
            pdf_path = Path(file_path)
            
            # Validate
            if not pdf_path.exists():
                messagebox.showerror("Error", f"File not found: {pdf_path.name}")
                continue
            
            if pdf_path.suffix.lower() != '.pdf':
                messagebox.showwarning("Warning", f"Not a PDF file: {pdf_path.name}")
                continue
            
            # Process the PDF
            self.process_pdf(pdf_path)
    
    def browse_file(self):
        """Open file browser."""
        from tkinter import filedialog
        
        file_path = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if file_path:
            self.process_pdf(Path(file_path))
    
    def process_pdf(self, pdf_path: Path):
        """Process a PDF file."""
        try:
            # Update UI
            self.status_label.config(text=f"Processing: {pdf_path.name}...")
            self.progress.pack(pady=(10, 0))
            self.progress.start(10)
            self.root.update()
            
            # Run extraction
            logger.info(f"Processing: {pdf_path.name}")
            
            # Full extraction
            extract_all_content(pdf_path, self.output_dir)
            
            # Formula extraction
            formulas = extract_formulas_advanced(pdf_path, self.output_dir)
            
            # Stop progress
            self.progress.stop()
            self.progress.pack_forget()
            
            # Show success
            output_folder = self.output_dir / f"{pdf_path.stem}_output"
            self.status_label.config(
                text=f"✓ Success! {len(formulas)} formulas extracted",
                fg="#008000"
            )
            
            # Success dialog
            result = messagebox.askyesno(
                "Success!",
                f"PDF converted successfully!\n\n"
                f"Output folder: {output_folder.name}\n"
                f"Tables, formulas, and markdown extracted.\n\n"
                f"Open output folder?",
                icon='info'
            )
            
            if result:
                # Open folder in Finder
                import subprocess
                subprocess.run(["open", str(output_folder)])
            
            # Reset status after a delay
            self.root.after(3000, lambda: self.status_label.config(
                text="Ready to convert more PDFs",
                fg="#666"
            ))
            
        except Exception as e:
            self.progress.stop()
            self.progress.pack_forget()
            self.status_label.config(text=f"Error: {str(e)}", fg="#cc0000")
            logger.error(f"Error processing {pdf_path.name}: {e}", exc_info=True)
            messagebox.showerror("Error", f"Failed to process PDF:\n{str(e)}")


def main():
    """Launch the drag-and-drop GUI."""
    try:
        root = tkdnd.Tk()
        app = PDFDropApp(root)
        root.mainloop()
    except ImportError:
        print("Error: tkinterdnd2 is required for drag-and-drop functionality")
        print("Install it with: pip install tkinterdnd2")
        sys.exit(1)


if __name__ == "__main__":
    main()
