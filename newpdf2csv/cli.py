import logging
import sys
from pathlib import Path
from typing import Optional, Literal

# Make project root importable when running this file directly (Run triangle)
try:
    ROOT = Path(__file__).resolve().parents[1]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
except Exception:
    pass

import pandas as pd
import typer

from newpdf2csv.converter import convert

app = typer.Typer(help="CLI tool for converting PDF tables to CSV using Docling.")


@app.command()
def convert_cli(
    pdf_path: str = typer.Argument(..., help="Path to the input PDF file."),
    output_dir: Optional[str] = typer.Option(
        ".", "--output-dir", "-o", help="Directory to save output files."
    ),
    rtl: bool = typer.Option(
        False,
        "--rtl/--no-rtl",
        help="Whether to reverse text for right-to-left format (default=False). "
        "Use '--rtl' to reverse the text.",
    ),
    output_format: Literal[
        "csv", "xlsx"
    ] = typer.Option(  # Update output_format parameter
        "csv",
        "--output-format",
        "-f",
        help="Format to save the output files. Options are 'csv' and 'xlsx'. Defaults to 'csv'.",
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose (DEBUG) logging."
    ),
):
    """
    Convert a PDF file to CSV(s) or XLSX(s) and optionally store them in output_dir.
    """
    # Configure logging
    if verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)

    logging.info(
        f"Starting conversion for {pdf_path}, rtl={rtl}, output_format={output_format} ..."
    )

    try:
        dfs = convert(
            pdf_path,
            output_dir=output_dir,
            rtl=rtl,
            output_format=output_format,
            index=False,
        )
        logging.info(f"Extracted {len(dfs)} table(s) from {pdf_path}.")
    except FileNotFoundError as fnf_err:
        logging.error(str(fnf_err))
    except Exception as exc:
        logging.error(f"Error during PDF conversion: {exc}", exc_info=True)


def main():
    """Entry point for the CLI when invoked as a module."""
    app()


@app.command("drag-drop")
def drag_drop(
    output_dir: Optional[str] = typer.Option(
        ".", "--output-dir", "-o", help="Directory to save the combined CSV."
    ),
    postprocess: bool = typer.Option(
        False,
        "--postprocess/--no-postprocess",
        help="Run paragraph postprocessing on extracted text (creates csvoutput_paragraphs_v2.csv)",
    ),
    postprocess_method: Literal["simple", "heuristic"] = typer.Option(
        "heuristic",
        "--postprocess-method",
        help="Paragraph merging method to use when --postprocess is enabled.",
    ),
):
    """Open a simple drag-and-drop / file picker to choose a PDF and convert it.

    The command will convert extracted tables and write a single combined CSV
    named <pdf-stem>_combined.csv into `output_dir`.
    """
    # Try launching a small PySimpleGUI window if available, otherwise use a
    # tkinter file dialog as a fallback.
    pdf_path = None
    try:
        import PySimpleGUI as sg

        layout = [
            [sg.Text("Drop a PDF file here or use Browse" )],
            [sg.Input(key="-FILE-", enable_events=True), sg.FileBrowse(file_types=("PDF Files", "*.pdf"))],
            [sg.Button("Convert"), sg.Button("Cancel")],
        ]
        window = sg.Window("PDF -> CSV (drag & drop)", layout, finalize=True)
        while True:
            event, values = window.read()
            if event in (sg.WIN_CLOSED, "Cancel"):
                pdf_path = None
                break
            if event == "Convert":
                pdf_path = values.get("-FILE-")
                break
        window.close()
    except Exception:
        # Fallback to tkinter file dialog
        try:
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            pdf_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
            root.destroy()
        except Exception:
            # Final fallback: ask for a path on the console
            pdf_path = input("Enter path to PDF file: ").strip()

    if not pdf_path:
        typer.echo("No PDF selected — exiting.")
        raise typer.Exit(code=1)

    typer.echo(f"Converting: {pdf_path}")
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        dfs = convert(pdf_path, output_dir=str(out_dir), output_format="csv")
    except FileNotFoundError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=2)
    except Exception as e:
        typer.echo(f"Conversion error: {e}")
        raise typer.Exit(code=3)

    stem = Path(pdf_path).stem
    combined_path = out_dir / f"{stem}_combined.csv"

    if not dfs:
        # Write an informative CSV when no tables were found
        pd.DataFrame([{"source": pdf_path, "message": "No tables found in PDF"}]).to_csv(
            combined_path, index=False
        )
        typer.echo(f"Wrote (no-tables) output: {combined_path}")
        raise typer.Exit()

    # Annotate tables with _table index and union columns, then write combined CSV
    annotated = []
    for i, df in enumerate(dfs, start=1):
        df_copy = df.copy()
        df_copy["_table"] = i
        annotated.append(df_copy)

    try:
        combined = pd.concat(annotated, ignore_index=True, sort=False)
        combined.to_csv(combined_path, index=False)
        typer.echo(f"Wrote combined CSV: {combined_path}")
    except Exception as e:
        typer.echo(f"Failed to write combined CSV: {e}")
        raise typer.Exit(code=4)

    # Optionally run paragraph postprocessing on a text-extracted CSV
    if postprocess:
        try:
            # Import from csv(old) directory where the old scripts are archived
            import sys
            from pathlib import Path as P
            old_scripts = P(__file__).resolve().parents[1] / "csv(old)"
            if str(old_scripts) not in sys.path:
                sys.path.insert(0, str(old_scripts))
            
            # Now try the imports
            try:
                from pdf2csv import postprocess as pp
            except ImportError:
                typer.echo("Warning: postprocess module not found, skipping paragraph processing")
                pp = None

            stem = Path(pdf_path).stem
            out_folder = out_dir / f"{stem}_out"
            text_path = out_folder / "csvoutput_text.txt"
            paragraphs_out = out_folder / "csvoutput_paragraphs_v2.csv"

            if not text_path.exists():
                # Try to produce a text extraction as a fallback
                try:
                    import cvs2
                    text_path.parent.mkdir(parents=True, exist_ok=True)
                    cvs2.pdf_to_csv(pdf_path, str(text_path))
                    typer.echo(f"Created text extraction: {text_path}")
                except Exception as e:
                    typer.echo(f"Could not create text extraction: {e}")

            if text_path.exists() and pp:
                pp.merge_lines_to_paragraphs(str(text_path), str(paragraphs_out), method=postprocess_method)
                typer.echo(f"Wrote paragraphs: {paragraphs_out}")
            else:
                typer.echo("No text extraction available to postprocess.")
        except Exception as e:
            typer.echo(f"Postprocessing failed: {e}")


if __name__ == "__main__":
    # If launched without args (e.g., VS Code Run triangle), open the picker directly.
    if len(sys.argv) == 1:
        try:
            drag_drop()
        except Exception:
            # Fall back to CLI app (will show help)
            app()
    else:
        app()
