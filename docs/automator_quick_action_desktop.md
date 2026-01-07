Automator Quick Action / Desktop Shortcut
======================================

This document shows how to create a one-click Finder Quick Action (or
desktop shortcut) that runs the project's PDF→CSV processor using the
project virtualenv. The repository includes a helper script:

- `tools/desktop_quick_action.sh` — runs `pdf2csv.drag_drop` on selected PDFs

Steps to create a Finder Quick Action
------------------------------------

1. Open the Automator app (bundled with macOS).
2. Choose "New Document" → "Quick Action".
3. At the top of the workflow set:
   - "Workflow receives current" -> "files or folders"
   - In: "Finder.app"
4. From the Actions library drag "Run Shell Script" into the workflow.
   - Set "Shell" to "/bin/bash" and "Pass input" to "as arguments".
5. In the script area paste a call to the helper script (update the path if
   your project is not in the same place):

   /Users/yourname/path/to/cognitomeAI/tools/desktop_quick_action.sh "$@"

   (Replace the path with the absolute path to this repository.)
6. Save the Quick Action with a descriptive name, e.g. "Convert PDF to CSV".

Usage
-----
- In Finder, right-click a PDF, choose "Quick Actions" → "Convert PDF to CSV".
- The Quick Action will run the helper script which calls the project's
  venv Python and processes the PDF. Output will be written to:
  `cvs.output/<pdf-stem>_out/`.

Notes and troubleshooting
-------------------------
- Ensure your project's venv exists at `./.venv` relative to the repo root.
  The helper script uses that path to invoke Python. If your venv is elsewhere
  edit `tools/desktop_quick_action.sh` and update `VENV_PY`.
- You may need to grant Automator / Finder the permission to run scripts and
  access files (System Preferences → Security & Privacy → Privacy).
- The script writes log lines to standard output. You can open the Console app
  to see logs if something doesn't run.

Creating a Desktop App (optional)
---------------------------------
If you prefer a clickable app on the Desktop:

1. In Automator choose "New Document" → "Application".
2. Add a "Run Shell Script" action as above and call the helper script.
3. Save the application (e.g. `Convert PDF to CSV.app`) and drag it to the
   Dock or Desktop. Dragging a PDF onto the app icon will run the workflow.
