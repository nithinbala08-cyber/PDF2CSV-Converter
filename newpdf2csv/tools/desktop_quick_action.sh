#!/usr/bin/env bash
# Helper script for a Finder/Automator Quick Action or desktop shortcut.
#
# Usage (Automator passes selected files as arguments):
#   /path/to/desktop_quick_action.sh "$@"
#
# The script runs the project's virtualenv python and invokes the headless
# processor module `pdf2csv.drag_drop` on each selected PDF. Outputs are written
# to `cvs.output/<stem>_out/` as in normal runs.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_PY="$ROOT_DIR/.venv/bin/python"

if [ ! -x "$VENV_PY" ]; then
  echo "Error: venv python not found at $VENV_PY" >&2
  echo "Activate your project's venv or adjust this script to point to the correct python." >&2
  exit 2
fi

process_file() {
  local file="$1"
  if [ ! -f "$file" ]; then
    echo "Skipping non-file: $file" >&2
    return
  fi
  echo "Processing: $file"
  # Run the headless processor used by the GUI
  "$VENV_PY" -m pdf2csv.drag_drop "$file" || {
    echo "Processing failed for: $file" >&2
  }
}

if [ "$#" -eq 0 ]; then
  # Read from stdin (Automator may pipe files)
  while IFS= read -r line; do
    process_file "$line"
  done
else
  for f in "$@"; do
    process_file "$f"
  done
fi

exit 0
