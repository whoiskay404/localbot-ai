#!/usr/bin/env python3
"""Validate JSONL training and evaluation datasets.

Usage: python scripts/validate_dataset.py datasets/training/*.jsonl datasets/validation/*.jsonl
"""

import sys
from pathlib import Path

from localbot.evaluation.datasets import validate_files


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    problems = validate_files([Path(a) for a in sys.argv[1:]])
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s) in {len(sys.argv) - 1} file(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
