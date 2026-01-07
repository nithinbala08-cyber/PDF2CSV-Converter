"""Thin wrapper around the existing converter logic for one-click runs.

If the original `pdf2csv.converter` module exists (in Downloads folder), we delegate to it;
otherwise we provide a very small fallback that returns an empty list (no tables) so the
drag-drop flow still produces downstream text/paragraph outputs via fallback.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import pandas as pd

# Try to import from the Downloads pdf2csv-main project
try:
    downloads_pdf2csv = Path.home() / "Downloads" / "pdf2csv-main"
    if downloads_pdf2csv.exists() and str(downloads_pdf2csv) not in sys.path:
        sys.path.insert(0, str(downloads_pdf2csv))
    
    from pdf2csv.converter import convert as real_convert  # type: ignore
except Exception:  # fallback minimal implementation
    real_convert = None  # type: ignore


def convert(*args, **kwargs) -> List[pd.DataFrame]:  # type: ignore
    if real_convert:
        return real_convert(*args, **kwargs)
    # No table extraction engine available in this environment
    return []
