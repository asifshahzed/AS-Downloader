"""Root launcher script for Social Downloader (All Downloader)."""

import sys
from pathlib import Path

# Ensure project root directory is in sys.path
project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from all_downloader.app.main import main

if __name__ == "__main__":
    main()
