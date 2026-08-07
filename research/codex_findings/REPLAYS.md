# Replay data policy

Raw top-ladder replay corpora are intentionally not committed to GitHub. The
official daily dataset may be many gigabytes, and replay files should be treated
as immutable inputs with a small committed manifest.

Official announcement:

https://www.kaggle.com/competitions/kaggriculture/discussion/731215

Known route-provenance episode from the v22 contribution card:

```text
episode_id: 90473746
submission_id: 55299523
seat: 0
route_source: roma
```

Replay used by Claude's later `28fc682` meta update:

```text
episode_id: 90666168
players: Wufang Hong vs Azelearn
reported_rewards: 125873 vs 121262
reported_ranks_at_analysis: 1 vs 9
derived_tool: tools/analyze_replay.py
```

## Recommended local layout

```text
replay_data/                 # gitignored, outside this folder
  raw/<episode-id>.json
  manifests/episodes.jsonl
  derived/openings.parquet
  derived/daily_farm_state.parquet
  derived/market_flows.parquet
```

For every downloaded episode, record:

- episode and submission IDs;
- agent names/IDs if public;
- creation time;
- engine version/configuration;
- seats and final rewards;
- source URL or dataset partition;
- file SHA-256;
- whether the episode was selected before or after evaluating a candidate.

Derived strategy features should include daily crop/animal counts, land timing,
hands hired, CARE/FEED/FERTILIZE rates, market quantities, movement, deposits,
and terminal stranded inventory.
