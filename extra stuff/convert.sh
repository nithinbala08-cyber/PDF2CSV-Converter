#!/bin/bash
# Quick wrapper script to run the PDF converter
# Usage: ./convert.sh [pdf_file]

cd "$(dirname "$0")" || exit 1

PYTHON=".venv/bin/python"

if [ ! -f "$PYTHON" ]; then
    echo "Error: Virtual environment not found at .venv/"
    echo "Please run: python3 -m venv .venv && .venv/bin/pip install docling pandas PyMuPDF"
    exit 1
fi

exec "$PYTHON" run_converter.py "$@"
