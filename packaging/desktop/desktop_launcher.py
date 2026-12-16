"""Frozen application entry point for macOS and Linux."""
import os

from tensora.desktop_window import run

if __name__ == "__main__":
    raise SystemExit(run(smoke_test=os.environ.get("TENSORA_DESKTOP_SMOKE_TEST") == "1"))
