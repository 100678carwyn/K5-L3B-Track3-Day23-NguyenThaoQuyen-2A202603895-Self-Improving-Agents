"""Compatibility alias for run.py check."""
import argparse
import sys

from run import main


if __name__ == "__main__":
    import os as _os, subprocess as _subprocess, sys as _sys

    # Windows defaults to a legacy code page; restart in UTF-8 mode so Vietnamese text prints and loads.
    if _sys.platform == "win32" and not _sys.flags.utf8_mode:
        _os.environ["PYTHONUTF8"] = "1"
        raise SystemExit(_subprocess.call([_sys.executable, "-X", "utf8", *_sys.argv]))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kiểm tra checkpoint")
    parser.add_argument("--cp", type=int, choices=range(7), required=True)
    sys.exit(main(["check", f"CP{parser.parse_args().cp}"]))
