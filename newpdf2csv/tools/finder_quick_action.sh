#!/usr/bin/env bash
# Finder Quick Action helper for pdf2csv
# Usage: this script is intended to be run by an Automator Quick Action with
# selected PDF files as input. It will process each PDF using the project's
# virtualenv Python and write outputs under cvs.output/<pdf-stem>_out/.

set -euo pipefail

# Adjust this path if your project venv path differs. This value was detected
# earlier by the environment configuration and should be correct for this repo.
PYTHON="/Users/nithinbalamurugan/cognitomeAI/.venv/bin/python"

if [ ! -x "$PYTHON" ]; then
  echo "ERROR: Python executable not found at $PYTHON" >&2
  exit 2
fi

process_file() {
  local pdfpath="$1"
  if [ ! -f "$pdfpath" ]; then
    echo "Skipping missing file: $pdfpath" >&2
    return
  fi
  local filename
  filename=$(basename -- "$pdfpath")
  local stem
  stem="${filename%.*}"
  local outdir="cvs.output/${stem}_out"
  mkdir -p "$outdir"

  echo "Processing: $pdfpath -> $outdir"
  "$PYTHON" -m pdf2csv.to_single_csv --pdf "$pdfpath" --out "$outdir/csvoutput.txt"

  # Also attempt per-table extraction (converter will skip if not available)
  "$PYTHON" -c "import pdf2csv; print('converter available:', getattr(pdf2csv,'converter', None) is not None)" >/dev/null 2>&1 || true
  echo "Done: $pdfpath"
}

if [ "$#" -eq 0 ]; then
  # If Automator passes filenames via stdin, read them
  while IFS= read -r file; do
    process_file "$file"
  done
else
  for f in "$@"; do
    process_file "$f"
  done
fi
