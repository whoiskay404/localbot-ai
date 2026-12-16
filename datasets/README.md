# Datasets

| Path | Purpose |
| --- | --- |
| `training/` | SFT and DPO examples (format samples, far too few to train on) |
| `validation/` | Held-out examples for tuning decisions |
| `evaluation/` | Test cases never used for training |

All records were written for this repository and are marked `synthetic: true`, `reviewed: false`. Review them yourself before use.

Formats: SFT records have `meta` and `messages`; DPO records have `meta`, `prompt`, `chosen`, `rejected`.

```bash
python scripts/validate_dataset.py datasets/training/*.jsonl datasets/validation/*.jsonl
```

The validator checks schema, duplicate ids, duplicate prompts across files (train/eval leakage) and common secret patterns.
It does not judge correctness. Put private data in `datasets/private/`, which is git-ignored.

`evaluation/code_review.jsonl` deliberately contains cases the built-in checker misses (indirect SQL, path traversal), so recall below 1.0 is expected.
