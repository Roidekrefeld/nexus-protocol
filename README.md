# NEXUS — Minimal Token Communication Pattern

**NE**twork e**X**change with **U**ltra-low **S**emantics overhead

NEXUS is an open protocol for communicating with LLMs and between LLM agents at
**maximum information density per token**, without losing accuracy.

It is not "write shorter". It is a *measured* pattern: every rule and every
abbreviation in the vocabulary must prove, with real tokenizers, that it
actually saves tokens.

> Priority: **Accuracy > Clarity > Token efficiency**

## Why

- Every token costs money, latency and context window.
- Agent-to-agent pipelines (e.g. OpenClaw → LLM → next agent) repeat the same
  context and boilerplate over and over.
- Shorter text is **not** automatically fewer tokens. Symbols like `∴` or
  invented abbreviations can cost *more* tokens than the plain English word.
  NEXUS therefore ships with a benchmark and only keeps what wins.

## Compression levels

| Level | Name | Use for | Style |
|---|---|---|---|
| `NEXUS-1` | Compact | default, humans | normal language, no filler, no repetition |
| `NEXUS-2` | Dense | technical workflows | `KEY: value` blocks, shared vocabulary, implicit context |
| `NEXUS-3` | Extreme | machine-to-machine | minimal syntax, output only, no prose |

## Example

Natural (verbose):

> I would like you to check whether the server is reachable. If it is not,
> please analyze possible causes and suggest a solution.

NEXUS-2:

```
DO: check server reachable
IF down: WHY → FIX
```

Real token counts for this and other cases: run the benchmark (below).

## Quick start

1. Pick a level and copy its system prompt from [`prompts/`](prompts/).
2. Read the protocol in [`SPEC.md`](SPEC.md).
3. Measure:

```bash
pip install -r requirements.txt
python benchmark/nexus_bench.py            # compare natural vs NEXUS cases
python benchmark/nexus_bench.py --vocab    # test every vocabulary token
```

## Repository layout

```
SPEC.md                    protocol specification v0.1
prompts/                   system prompts for NEXUS-1/2/3 and agent mode
benchmark/nexus_bench.py   token benchmark (tiktoken, optional HF tokenizers)
benchmark/cases.jsonl      test cases: same request, different levels
benchmark/vocab.json       the NEXUS vocabulary, checked by --vocab
examples/                  real-world usage (e.g. agent pipelines)
```

## Roadmap

- [x] v0.1 spec, prompts, benchmark harness
- [ ] Baseline measurements across tokenizers (OpenAI o200k/cl100k, Llama, Mistral, Qwen)
- [ ] Prune vocabulary entries that lose tokens
- [ ] Output-side benchmark: does the model answer correctly *and* shorter?
- [ ] Accuracy eval: same task, natural vs NEXUS, compare answer quality
- [ ] NEXUS-3 wire format for agents (JSON-light / key-value)
- [ ] Python helper library (`nexus.compress()`, `nexus.expand()`)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The one rule: **every change to the
vocabulary or the prompts needs benchmark numbers.**

## License

MIT
