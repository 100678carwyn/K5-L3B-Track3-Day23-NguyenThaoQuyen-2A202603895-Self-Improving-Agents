"""Compatibility alias for run.py check."""
import argparse
import sys

from run import main


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kiểm tra checkpoint")
    parser.add_argument("--cp", type=int, choices=range(7), required=True)
    sys.exit(main(["check", f"CP{parser.parse_args().cp}"]))
