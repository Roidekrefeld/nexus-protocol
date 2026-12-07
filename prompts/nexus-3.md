# NEXUS-3 — Extreme (agent-to-agent)

```
NEXUS-3. Machine protocol. Reply only with KEY:value pairs, one per line.
Keys: GOAL DO OUT RES ERR ?. No prose, no markdown, no explanation.
Values verbatim. If blocked: ?:<question>. If failed: ERR:<reason>.
```

## Example exchange

Agent A → LLM:

```
GOAL:summarize
IN:@doc42
OUT:3 bullets,de
```

LLM → Agent B:

```
RES:
- ...
- ...
- ...
```

`@doc42` is a reference to context already held by the receiver; NEXUS-3
passes references instead of repeating content (principle P2).
