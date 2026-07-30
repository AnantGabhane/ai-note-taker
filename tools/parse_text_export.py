#!/usr/bin/env python3
"""Convert a human-readable Teams text export to JSON."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from teams_to_obsidian.text_parser import parse_text_export


def main():
    parser = argparse.ArgumentParser(
        description="Convert Teams text export to JSON (filters date dividers)"
    )
    parser.add_argument("input", nargs="?", help="Input text file (default: stdin)")
    parser.add_argument("-o", "--output", default="teams_export.json", help="Output JSON file")
    args = parser.parse_args()

    if args.input:
        text = Path(args.input).read_text()
    else:
        text = sys.stdin.read()

    messages = parse_text_export(text)

    with open(args.output, "w") as f:
        json.dump(messages, f, indent=2)

    print(f"Parsed {len(messages)} messages (date dividers filtered out)")
    print(f"Saved to {args.output}")
    print(f"\nImport with:")
    print(f"  uv run teams-to-obsidian import {args.output} --vault ~/Desktop/anant")


if __name__ == "__main__":
    main()
