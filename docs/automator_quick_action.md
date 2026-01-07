Automator Quick Action: Run pdf2csv on selected PDFs
--------------------------------------------------

This document shows a minimal Automator Quick Action you can create on macOS
so that you can right-click one or more PDF files in Finder and run the
pdf2csv pipeline (the quick-action calls the script `tools/finder_quick_action.sh`).

1) Make the wrapper script executable

   In Terminal (from project root):

   ```bash
   chmod +x tools/finder_quick_action.sh
   ```

2) Open Automator and create a new Quick Action

   - Application: Automator -> File -> New -> Quick Action
   - Workflow receives current: "files or folders" in "Finder"

3) Add a "Run Shell Script" action

   - Drag "Run Shell Script" into the workflow
   - Set "Shell" to "/bin/bash" (or "/bin/zsh")
   - Set "Pass input" to "as arguments"
   - Use the following script body (adjust the project path if necessary):

   ```bash
   #!/usr/bin/env bash
   # Change directory to the project so the script can find the venv and modules
   cd /Users/nithinbalamurugan/cognitomeAI || exit 1

   # Call the helper script with each selected file
   for f in "$@"; do
     ./tools/finder_quick_action.sh "$f"
   done
   ```

4) Save the Quick Action

   - Save it with a name like "pdf2csv - Process PDF"
   - It will now appear in Finder's right-click menu under "Quick Actions"

Notes
-----
- The wrapper uses the project's venv at `/Users/nithinbalamurugan/cognitomeAI/.venv/bin/python`.
  If your venv path is different, edit `tools/finder_quick_action.sh` and update the PYTHON variable.
- The script creates per-file output directories under `cvs.output/<pdf-stem>_out/` and writes
  a combined CSV to `csvoutput.txt` inside that folder.
- If you later want the Quick Action to run without changing directory, replace `./tools/...` with
  the absolute path to the wrapper script.

Optional: create a macOS Service that watches a folder (drop folder) and runs the same script.
