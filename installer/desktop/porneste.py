"""Entry point of ArhivaNotariala.exe (built by PyInstaller from installer/desktop/ArhivaNotariala.spec)."""

import multiprocessing
import sys

from app.desktop import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
