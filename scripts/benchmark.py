#!/usr/bin/env python3
"""Measure latency and tokens/second against a running Ollama server.

Usage: python scripts/benchmark.py --model qwen3.8:27b --runs 5
Also reports tool-call reliability: the share of prompts answered with the expected tool call.
Results depend on your hardware, quantisation and context size; record all three.
"""

import argparse
import json
import statistics
import sys
import time

from localbot.models.base import ModelError
from localbot.models.ollama import OllamaProvider
from localbot.tools.gateway import builtin_tools

PROMPTS = [
    "Explain in three sentences why parameterised queries prevent SQL injection.",
    "Write a Python function that safely joins a user-supplied filename to a base directory.",
]

TOOL_CASES = [
    ("Show me the contents of app.py", "read_file", "app.py"),
    ("Search the workspace for the text 'password'", "search_code", "password"),
    ("List the files in the src directory", "list_files", "src"),
]


def tool_reliability(provider: OllamaProvider) -> float:
    schemas = [
        {"type": "function", "function": {
            "name": t.name, "description": t.description, "parameters": t.args_model.model_json_schema()}}
        for t in builtin_tools()
    ]
    passed = 0
    for prompt, name, value in TOOL_CASES:
        calls = provider.chat([{"role": "user", "content": prompt}], tools=schemas).tool_calls
        passed += bool(calls) and calls[0].name == name and value in map(str, calls[0].arguments.values())
    return passed / len(TOOL_CASES)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--num-ctx", type=int, default=16384)
    args = parser.parse_args()
    provider = OllamaProvider(args.model, num_ctx=args.num_ctx, temperature=0.0)
    latencies: list[float] = []
    speeds: list[float] = []
    try:
        provider.chat([{"role": "user", "content": "Reply with OK."}])  # warm up, excluded
        for _ in range(args.runs):
            for prompt in PROMPTS:
                start = time.perf_counter()
                result = provider.chat([{"role": "user", "content": prompt}])
                latencies.append(time.perf_counter() - start)
                if result.tokens_per_second:
                    speeds.append(result.tokens_per_second)
        reliability = tool_reliability(provider)
    except ModelError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "model": args.model, "num_ctx": args.num_ctx, "requests": len(latencies),
        "latency_s_median": round(statistics.median(latencies), 2),
        "latency_s_max": round(max(latencies), 2),
        "tokens_per_s_median": round(statistics.median(speeds), 1) if speeds else None,
        "tool_call_reliability": round(reliability, 2),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
