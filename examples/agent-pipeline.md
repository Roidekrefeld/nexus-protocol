# Example: NEXUS in an agent pipeline

Setup: a Raspberry Pi runs an orchestrator (e.g. OpenClaw), which sends tasks
to a remote LLM API and hands results to a second agent.

```
[Orchestrator] --N3--> [LLM] --N3--> [Agent B] --N1--> [Human]
```

## 1. Orchestrator → LLM (NEXUS-3)

System prompt: `prompts/nexus-3.md`

```
GOAL:triage
IN:@log_2026-12-07
OUT:severity,cause,FIX
```

## 2. LLM → Agent B (NEXUS-3)

```
severity:high
cause:disk full /var/log
FIX:journalctl --vacuum-size=200M
```

## 3. Agent B → Human (NEXUS-1)

```
Disk /var/log was full. Freed space with: journalctl --vacuum-size=200M
```

## Where the savings come from

1. **References instead of content** (`@log_2026-12-07`): the log is sent once,
   later messages only point to it.
2. **No prose between machines**: N3 drops every sentence nobody reads.
3. **Human-facing step stays readable**: only the last hop uses N1.

Measure your own pipeline: add your real messages to `benchmark/cases.jsonl`.
