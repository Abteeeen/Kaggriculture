# Note on Claude's newer commits

This research commit is rebased onto:

```text
71df4bc Flag a confound in parameter sweeps against the dumper baseline
28fc682 Adopt the meta build from leaderboard replays: 6/20 -> 19/20 vs dumper
9485b1c Add verified submission builder
```

Claude downloaded episode `90666168`, compared the rank-1 and rank-9 agents,
added `tools/analyze_replay.py`, and changed farmbot's target mix.

## Work that is already done

Do not ask Claude to repeat these conclusions:

- movement percentage alone is not the main bottleneck;
- the static market-capacity model underestimated town-supported premium volume;
- the useful meta is 75 tiles, not all 100;
- target mix is approximately 12 melon, 8 cows, 6 sheep, 42 strawberry, and
  7 wheat, with no geese;
- the fourth quadrant is usually not purchased;
- independent per-entry mix rounding could allocate more assets than tiles;
- a verified submission builder is now present.
- sweeps against `dumper.py` now warn that shared `FARMBOT_*` environment
  overrides change both agents for labor, land, and herd parameters.

These changes moved farmbot from 6/20 to 19/20 versus the dumper, with mean score
increasing from about $38k to $64,992. Codex reproduced that result exactly.
Direct evaluation against the extracted agents was also completed:

| Opponent | Farmbot wins | Farmbot mean | Opponent mean |
|---|---:|---:|---:|
| dumper | 19/20 | $64,992 | $50,642 |
| v22 | 0/20 | $42,744 | $173,568 |
| structured | 0/20 | $47,763 | $151,552 |

The meta update helps, but the remaining gap is execution, labor utilization,
fertilizer, logistics, and adaptive scheduling—not the target mix alone.

## Defects rechecked after `28fc682`

The following remain in the updated source:

1. `farmbot/jobs.py` can emit more simultaneous crop planting jobs than owned
   seeds; the engine then atomically converts all those plant actions to PASS.
2. `farmbot/planner.py::plan_hires` still adds both `hires_today` and the current
   hand count when pricing the next hire, double-counting hired workers.
3. Shed pressure remains a global overflow quantity applied independently to
   every product.
4. Market sales are still sorted by total order proceeds rather than marginal
   urgency/value.
5. Town-drain forecast is still computed and unused in live sales planning.
6. The arena still alternates seats without pairing every seed in both seats.
7. The existing test suite still has module-level engine `importorskip` behavior.

## Updated recommendation

Treat `28fc682` as Claude's new candidate, not as the old $45k baseline. Compare
it directly against both extracted agents with paired seats. Fix the two action
allocation bugs before interpreting small strategy changes, because silent PASS
actions can hide the value of an otherwise correct target mix.
