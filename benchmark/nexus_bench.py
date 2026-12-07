#!/usr/bin/env python3
"""NEXUS token benchmark.

Compares token counts of the same request written in natural language and in
NEXUS levels, across several tokenizers. With --vocab it checks every
vocabulary entry: does the short key really cost fewer tokens than its
meaning?

Usage:
    python benchmark/nexus_bench.py
    python benchmark/nexus_bench.py --vocab
    python benchmark/nexus_bench.py --tokenizers o200k_base cl100k_base hf:Qwen/Qwen2.5-7B
    python benchmark/nexus_bench.py --markdown > results.md
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_TOKENIZERS = ["o200k_base", "cl100k_base"]
LEVELS = ["natural", "n1", "n2", "n3"]


# --------------------------------------------------------------------------- #
# Tokenizers
# --------------------------------------------------------------------------- #
def load_tokenizer(name: str):
    """Return (label, count_fn). Supports tiktoken encodings, hf:<model>, approx."""
    if name == "approx":
        # Rough heuristic, only for offline smoke tests. Never publish these numbers.
        pat = re.compile(r"\w+|[^\w\s]", re.UNICODE)
        return "approx (heuristic!)", lambda s: sum(
            max(1, len(t) // 4) if t.isascii() else len(t.encode()) // 2 or 1
            for t in pat.findall(s)
        )
    if name.startswith("hf:"):
        from transformers import AutoTokenizer  # optional dependency

        tok = AutoTokenizer.from_pretrained(name[3:])
        return name, lambda s: len(tok.encode(s, add_special_tokens=False))
    import tiktoken

    enc = tiktoken.get_encoding(name)
    return name, lambda s: len(enc.encode(s))


# --------------------------------------------------------------------------- #
# Benchmarks
# --------------------------------------------------------------------------- #
def load_cases(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def bench_cases(cases, tokenizers):
    rows = []
    for case in cases:
        for label, count in tokenizers:
            base = count(case["natural"])
            row = {"case": case["id"], "tokenizer": label, "natural": base}
            for lvl in LEVELS[1:]:
                if lvl in case:
                    n = count(case[lvl])
                    row[lvl] = n
                    row[f"{lvl}_save"] = 1 - n / base if base else 0.0
            rows.append(row)
    return rows


def bench_vocab(vocab, tokenizers):
    rows = []
    for entry in vocab:
        for label, count in tokenizers:
            # Measure in context (" KEY:" with leading space) — that's how keys appear mid-text.
            short = count(f" {entry['key']}:") if entry.get("is_key") else count(f" {entry['key']}")
            long = count(f" {entry['meaning']}")
            rows.append({
                "key": entry["key"], "meaning": entry["meaning"], "tokenizer": label,
                "short": short, "long": long,
                "verdict": "keep" if short < long else ("neutral" if short == long else "DROP"),
            })
    return rows


# --------------------------------------------------------------------------- #
# Output
# --------------------------------------------------------------------------- #
def pct(x):
    return f"{x * 100:+.0f}%".replace("+", "-") if x > 0 else f"+{abs(x) * 100:.0f}%"


def print_cases(rows, md: bool):
    hdr = ["case", "tokenizer", "natural", "N1", "N2", "N3"]
    lines = []
    for r in rows:
        cells = [r["case"], r["tokenizer"], str(r["natural"])]
        for lvl in ("n1", "n2", "n3"):
            cells.append(f"{r[lvl]} ({pct(r[lvl + '_save'])})" if lvl in r else "–")
        lines.append(cells)
    _table(hdr, lines, md)

    # Summary per tokenizer
    print()
    by_tok = {}
    for r in rows:
        by_tok.setdefault(r["tokenizer"], []).append(r)
    sum_lines = []
    for tok, rs in by_tok.items():
        cells = [tok, str(sum(r["natural"] for r in rs))]
        for lvl in ("n1", "n2", "n3"):
            have = [r for r in rs if lvl in r]
            if have:
                tot_n = sum(r["natural"] for r in have)
                tot_l = sum(r[lvl] for r in have)
                cells.append(f"{tot_l} ({pct(1 - tot_l / tot_n)})")
            else:
                cells.append("–")
        sum_lines.append(cells)
    _table(["tokenizer", "natural total", "N1 total", "N2 total", "N3 total"], sum_lines, md)


def print_vocab(rows, md: bool):
    _table(["key", "meaning", "tokenizer", "key tok", "meaning tok", "verdict"],
           [[r["key"], r["meaning"], r["tokenizer"], str(r["short"]), str(r["long"]), r["verdict"]]
            for r in rows], md)


def _table(hdr, lines, md):
    if md:
        print("| " + " | ".join(hdr) + " |")
        print("|" + "---|" * len(hdr))
        for l in lines:
            print("| " + " | ".join(c.replace("|", "\\|") for c in l) + " |")
        return
    widths = [max(len(h), *(len(l[i]) for l in lines)) for i, h in enumerate(hdr)]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    print(fmt.format(*hdr))
    print("  ".join("-" * w for w in widths))
    for l in lines:
        print(fmt.format(*l))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", type=Path, default=HERE / "cases.jsonl")
    ap.add_argument("--vocab-file", type=Path, default=HERE / "vocab.json")
    ap.add_argument("--vocab", action="store_true", help="benchmark vocabulary entries instead of cases")
    ap.add_argument("--tokenizers", nargs="+", default=DEFAULT_TOKENIZERS,
                    help="tiktoken encodings, hf:<model id>, or 'approx' (offline heuristic)")
    ap.add_argument("--markdown", action="store_true", help="print markdown tables")
    ap.add_argument("--json", action="store_true", help="print raw JSON rows")
    args = ap.parse_args(argv)

    toks = []
    for name in args.tokenizers:
        try:
            toks.append(load_tokenizer(name))
        except Exception as e:  # noqa: BLE001
            print(f"[skip] tokenizer {name}: {e.__class__.__name__}: {e}", file=sys.stderr)
    if not toks:
        sys.exit("No tokenizer available. Install requirements or use --tokenizers approx.")

    if args.vocab:
        rows = bench_vocab(json.loads(args.vocab_file.read_text(encoding="utf-8")), toks)
        printer = print_vocab
    else:
        rows = bench_cases(load_cases(args.cases), toks)
        printer = print_cases

    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        printer(rows, args.markdown)


if __name__ == "__main__":
    main()
