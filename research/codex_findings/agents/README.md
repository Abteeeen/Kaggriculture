# Extracted runnable agents

## `v22_price_impact.py`

Exact frozen artifact from cell 11 of the local v22 notebook.

- SHA-256: `62fb5a5f66f0011092a2b51e3192879ba583d5d815d761f176091c615657147a`
- Size: 18,609 bytes
- Route steps: 719
- Runtime adaptation: weed transaction repair and SELL-slot ranking
- Original research schema: Kaggriculture 1.32.4
- Intended use here: strong opponent and execution teacher

Do not prepend a comment to this file: that would break its frozen hash. Put
attribution in `../SOURCES_AND_ATTRIBUTION.md`.

## `structured_economic_policy.py`

Exact Python content of cell 15 of the structured-policy notebook after removing
the notebook-only `%%agentfile` line.

- SHA-256: `407b2fa7725f976df88995751ab17386aad0ce75c2cfa89df274561bc11289fa`
- Size: 65,743 bytes
- Runtime behavior: state-aware planning, job routing, market adjustment,
  opponent-visible supply estimation, fertilizer, and terminal handling
- Intended use here: adaptive baseline and implementation base

## Loader behavior

Both files expose a Kaggle-compatible last callable. They can be passed directly
to Claude's arena:

```bash
python tools/arena.py farmbot research/codex_findings/agents/v22_price_impact.py --games 20
python tools/arena.py farmbot research/codex_findings/agents/structured_economic_policy.py --games 20
```

They are research artifacts, not automatically approved final submissions.
