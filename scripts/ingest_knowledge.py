#!/usr/bin/env python3
"""Index Markdown notes. Equivalent to ``localbot ingest``."""

import sys

from localbot.cli import main

if __name__ == "__main__":
    sys.exit(main(["ingest", *sys.argv[1:]]))
