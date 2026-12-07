# NEXUS Protocol — Specification v0.1 (draft)

## 1. Goal

Maximize information per token in prompts, responses and agent messages,
while keeping every fact, identifier and constraint intact.

Priority order, used to break every conflict:

1. **Accuracy** — no fact, value, command or constraint may be lost.
2. **Clarity** — the receiver must not have to guess.
3. **Token efficiency** — only then: fewer tokens.

## 2. Core principles

| # | Principle | Meaning |
|---|---|---|
| P1 | No fluff | No greetings, politeness formulas, filler, hedging |
| P2 | Context reuse | Never re-explain what is already in context |
| P3 | Semantic compression | Say it densely, prefer plain high-frequency words |
| P4 | Implicit structure | Recurring structure via `KEY: value` blocks |
| P5 | Minimal output | Only the result that was asked for |
| P6 | No redundancy | No restating the question, no summaries of the answer |
| P7 | Adaptive detail | Expand automatically on ambiguity, risk or request |
| P8 | Measured, not guessed | A rule or token stays only if the benchmark shows it saves tokens |

## 3. Levels

### NEXUS-1 — Compact (default)
Normal sentences. Remove filler, intros, outros, repetition. Readable by anyone.

### NEXUS-2 — Dense
`KEY: value` lines using the vocabulary (§4). Fragments allowed. Arrows for
sequence. Context is referenced, not repeated.

### NEXUS-3 — Extreme
Machine-to-machine. One message = one block of `KEY:value` pairs separated by
newlines or `;`. No prose at all. Receiver must be a NEXUS-aware agent.

## 4. Vocabulary (v0.1, unvalidated)

Keys are chosen as **plain uppercase English words or common abbreviations**,
because these usually tokenize to a single token. Exotic symbols are
candidates only, until the benchmark confirms them.

| Key | Meaning |
|---|---|
| `CTX` | context / environment |
| `GOAL` | objective |
| `DO` | action to perform |
| `CHECK` | verify / inspect |
| `WHY` | find the cause |
| `FIX` | propose or apply a solution |
| `OUT` | required output format |
| `IF` | condition |
| `NOTE` | constraint or remark |
| `ERR` | error message (verbatim) |
| `?` | unknown / question back |
| `!` | critical |
| `->` | then / next step |

Candidates under test: `→`, `∴`, `OBJ`, `CHK`. See `benchmark/vocab.json`.

Rules:
- Identifiers, paths, commands, numbers and error messages are **never**
  abbreviated and are copied verbatim.
- A key may be omitted if it is unambiguous from context.

## 5. Message format (NEXUS-2/3)

```
CTX: <environment, only what is new or relevant>
GOAL: <objective>
DO: <step> -> <step> -> <step>
NOTE: <constraints>
OUT: <format, e.g. "commands only", "json", "1 sentence">
```

Response:

```
<result>
?: <only if something blocks the task>
```

## 6. Escalation (when to expand)

A NEXUS sender or receiver must switch to a lower level (more words) when:

- the request is ambiguous and a wrong guess is costly,
- the action is destructive or irreversible,
- safety, legal or medical context is involved,
- the receiver asked for an explanation.

## 7. Measurement

Token savings are reported per tokenizer as

```
savings = 1 - tokens(nexus) / tokens(natural)
```

A change to vocabulary or prompts is accepted only with benchmark output from
at least two tokenizers.

## 8. Open questions

- Does NEXUS-2 input degrade answer quality on smaller models?
- Is the system prompt overhead amortized? (break-even number of turns)
- German vs English: German costs more tokens; should NEXUS keys stay English?
