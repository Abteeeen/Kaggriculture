# Reproduced benchmark record

These are local simulator measurements, not official leaderboard results.

## Protocol

- Claude commit: `c6cc229ac525f64dcc1d1a6e675b9795fe8e3f2f`
- Python: 3.11
- Main engine: `kaggle-environments==1.32.5`
- Seeds: 1000 through 1019
- Games per row: 20
- Seats: alternated by game, but not paired on the same seed
- Workers: `--jobs 4`
- Default 720-step episodes

Because seeds are not paired across both seat orders, use these rows to identify
large effects only. The 20-0 results are decisive enough to set the rebuild
direction; small win-rate differences are not.

## Claude baseline reproduction

| First agent | Opponent | Wins | First mean | Opponent mean | First minimum |
|---|---|---:|---:|---:|---:|
| farmbot | starter | 20/20 | $45,397 | $3,500 | $35,901 |
| farmbot | baselines/dumper.py | 6/20 | $38,237 | $40,198 | $29,121 |

These match the README exactly.

## Updated Claude candidate (`28fc682`)

Claude pushed a replay-derived 75-tile target mix while this handoff was being
prepared. Re-running the same strong opponents after rebasing produced:

| First agent | Opponent | Wins | First mean | Opponent mean | First minimum |
|---|---|---:|---:|---:|---:|
| farmbot `28fc682` | dumper | 19/20 | $64,992 | $50,642 | $43,864 |
| farmbot `28fc682` | v22 | 0/20 | $42,744 | $173,568 | $19,687 |
| farmbot `28fc682` | structured | 0/20 | $47,763 | $151,552 | $36,938 |

The new target mix improves production but does not close the execution gap.
Both extracted agents remain necessary acceptance-test opponents.

## Extracted-agent comparisons

| First agent | Opponent | Wins | First mean | Opponent mean | Mean margin |
|---|---|---:|---:|---:|---:|
| farmbot | v22 | 0/20 | $30,255 | $185,902 | -$155,647 |
| farmbot | structured | 0/20 | $29,744 | $154,714 | -$124,970 |
| structured | starter | 20/20 | $162,166 | $3,496 | +$158,670 |
| structured | v22 | 0/20 | $108,883 | $135,480 | -$26,598 |
| v22 | starter | 20/20 | $201,005 | $3,500 | +$197,505 |

V22's score changes with the opponent because both agents share one market. A
single agent therefore has no opponent-independent “score.” Win rate across a
diverse pool is the target.

## Proposed town-rebalance stress test

The open official PR was tested at commit `dd71c18`, which includes the functional
town-rebalance commit `234b04c`.

| First agent | Opponent | Wins | First mean | Opponent mean |
|---|---|---:|---:|---:|
| farmbot | starter | 20/20 | $35,272 | $3,495 |
| farmbot | baselines/dumper.py | 13/20 | $35,608 | $31,223 |
| structured | v22 | 1/20 | $66,747 | $81,078 |

Absolute farmbot income fell about 22% versus starter, while its reserve policy
became more useful against the dumper. The PR is still open, so this is a scenario
test rather than the official current environment.

## Reproduction commands

```bash
python -m pytest tests -q
python tools/arena.py farmbot starter --games 20 --jobs 4 --quiet
python tools/arena.py farmbot baselines/dumper.py --games 20 --jobs 4 --quiet
python tools/arena.py farmbot research/codex_findings/agents/v22_price_impact.py --games 20 --jobs 4 --quiet
python tools/arena.py farmbot research/codex_findings/agents/structured_economic_policy.py --games 20 --jobs 4 --quiet
python tools/arena.py research/codex_findings/agents/structured_economic_policy.py starter --games 20 --jobs 4 --quiet
python tools/arena.py research/codex_findings/agents/structured_economic_policy.py research/codex_findings/agents/v22_price_impact.py --games 20 --jobs 4 --quiet
python tools/arena.py research/codex_findings/agents/v22_price_impact.py starter --games 20 --jobs 4 --quiet
```

## Next harness upgrade

For each seed `s`, schedule both `[A, B]` and `[B, A]`, then report:

- paired win/loss/tie counts;
- score margin per seed and seat;
- bootstrap and Wilson intervals;
- mean, median, 10th percentile, and minimum;
- invalid/no-op rate by operation;
- productive, movement, and PASS actions;
- actual market fills and realized revenue;
- p50/p95/p99 action latency;
- engine commit and full configuration.
