#!/usr/bin/env python3
"""
Helper script to save Teams export data from clipboard or stdin.

Usage:
    # After running the browser script, paste the JSON:
    python tools/save_export.py

    # Or pipe from a file:
    cat clipboard.txt | python tools/save_export.py
    
    # Or specify input file:
    python tools/save_export.py --input export.json
"""

import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Save Teams export data")
    parser.add_argument("--input", "-i", help="Input file (default: read from stdin)")
    parser.add_argument("--output", "-o", default="teams_export.json", help="Output file")
    args = parser.parse_args()

    if args.input:
        with open(args.input) as f:
            data = json.load(f)
    else:
        print("Paste the JSON from your browser (Ctrl+D when done):")
        data = json.load(sys.stdin)

    # Validate
    if not isinstance(data, list):
        print("Error: Expected a JSON array of messages")
        sys.exit(1)

    # Save
    with open(args.output, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"Saved {len(data)} messages to {args.output}")
    print(f"\nNow run:")
    print(f"  uv run teams-to-obsidian import {args.output} --vault ~/Desktop/anant")


if __name__ == "__main__":
    main()
