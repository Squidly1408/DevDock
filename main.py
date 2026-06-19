#!/usr/bin/env python3
"""DevDock - All-in-one developer utility hub."""

import sys
import os
from pathlib import Path

# Ensure project root is on sys.path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))


def check_dependencies():
    missing = []
    try:
        import customtkinter
    except ImportError:
        missing.append("customtkinter")
    try:
        import PIL
    except ImportError:
        missing.append("Pillow")
    if missing:
        print(f"Missing required packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)


if __name__ == "__main__":
    check_dependencies()
    from app.app import DevDockApp
    app = DevDockApp()
    app.run()
