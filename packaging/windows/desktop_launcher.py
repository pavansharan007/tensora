"""Entry point for the frozen Windows desktop application."""
import ctypes
import os
from pathlib import Path
import sys

from tensora.desktop_window import run


if __name__ == "__main__":
    # Qt is already imported. Start external llama.cpp tools with the regular
    # Windows DLL search order, free of PyInstaller's bundled DLL directory.
    ctypes.windll.kernel32.SetDllDirectoryW(None)
    bundle = Path(sys._MEIPASS).resolve()
    os.environ["PATH"] = os.pathsep.join(
        entry for entry in os.environ.get("PATH", "").split(os.pathsep)
        if entry and not Path(entry).resolve().is_relative_to(bundle)
    )
    raise SystemExit(run())
