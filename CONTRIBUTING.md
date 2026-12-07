# Contributing to NEXUS

## The rule

Every change to `SPEC.md`, `prompts/` or `benchmark/vocab.json` needs
benchmark output from **at least two tokenizers** in the pull request.

```bash
python benchmark/nexus_bench.py --markdown
python benchmark/nexus_bench.py --vocab --markdown
```

## Good contributions

- New test cases in `benchmark/cases.jsonl` (real prompts from your work)
- Measurements with more tokenizers (`--tokenizers hf:<model>`)
- Vocabulary entries that win, or removal of ones that lose
- Accuracy evaluations: does the model still answer correctly in NEXUS-2/3?

## Case format

One JSON object per line:

```json
{"id": "short-name", "natural": "...", "n1": "...", "n2": "...", "n3": "..."}
```

All levels must carry the same information. A case that drops a constraint to
save tokens is invalid.
