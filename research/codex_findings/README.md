# Codex research handoff

This folder is a reproducible handoff for the next Kaggriculture rebuild. It
contains the two runnable agents that were previously trapped inside notebooks,
the audit of Claude's baseline, measured head-to-head results, the announced
engine-change risk, and an implementation order.

The folder was rebased onto Claude commit `28fc682`, which landed while this
audit was running. That commit already adopts the 75-tile replay meta and rejects
movement percentage as the main bottleneck. Read `LATEST_BRANCH_NOTE.md` before
repeating work Claude has now completed.

## Read this first

The measured conclusion is simple:

1. Do **not** rebuild from `farmbot` alone.
2. Use `agents/structured_economic_policy.py` as the adaptive-policy baseline.
3. Use `agents/v22_price_impact.py` as the execution/opening teacher and strongest
   local sparring partner.
4. Retain Claude's modular arena, tests, exact price model, configuration system,
   and game dissector.
5. Fix the correctness and evaluation defects in `AUDIT.md` before tuning.

On the same 20 seeds under `kaggle-environments==1.32.5`, Claude's farmbot lost
all 20 games to each extracted agent. V22 also beat the structured policy 20-0.
These are local simulator results, not leaderboard claims.

## Contents

- `agents/v22_price_impact.py` — exact frozen 18,609-byte v22 artifact.
- `agents/structured_economic_policy.py` — exact standalone source extracted
  from the `%%agentfile` cell.
- `agents/README.md` — provenance, hashes, intended use, and warnings.
- `AUDIT.md` — verified strengths and concrete defects in Claude's branch.
- `BENCHMARKS.md` — reproducible results and commands.
- `V22_PROFILE.md` — machine-readable route statistics and what they disprove.
- `ENGINE_CHANGE.md` — current engine versus proposed town rebalance.
- `LATEST_BRANCH_NOTE.md` — what Claude fixed after the original audited commit
  and which defects still remain.
- `REBUILD_PLAN.md` — recommended architecture, experiments, and submission gates.
- `SOURCES_AND_ATTRIBUTION.md` — engine, competition, notebook, and public-agent
  provenance.
- `REPLAYS.md` — how to collect replay data without committing multi-GB
  datasets to Git.
- `tools/extract_agents.py` — deterministic notebook-to-agent extraction.

## Run the agents

From the repository root:

```bash
python tools/arena.py farmbot research/codex_findings/agents/v22_price_impact.py --games 20 --jobs 4
python tools/arena.py farmbot research/codex_findings/agents/structured_economic_policy.py --games 20 --jobs 4
python tools/arena.py research/codex_findings/agents/structured_economic_policy.py research/codex_findings/agents/v22_price_impact.py --games 20 --jobs 4
```

`tools/arena.py` intentionally exits with status 1 when its first agent does not
win a majority. A status-1 result is therefore not necessarily a crash.

## Important limits

- V22 is a deterministic 719-step route with narrow weed and SELL-slot repair.
  It is an opponent and a source of execution ideas, not a robust final policy.
- The structured policy is much stronger than farmbot locally, but is still
  only one policy family and needs paired-seat tests against a broad pool.
- The benchmark harness alternates seats but does not replay every seed in both
  seats. Correct that before making close decisions.
- No raw replay corpus is committed here. The official daily data can be many
  gigabytes; keep it outside Git and commit only manifests and derived features.
- Preserve attribution. Do not claim authorship of public route artifacts.

## Re-extract from the local notebooks

```bash
python research/codex_findings/tools/extract_agents.py \
  --v22-notebook 44-46-strict-future-top-30-v22-price-impact.ipynb \
  --structured-notebook kaggriculture-structured-economic-policy.ipynb \
  --output-dir research/codex_findings/agents
```

The extractor verifies the embedded v22 byte length and SHA-256 before writing.
