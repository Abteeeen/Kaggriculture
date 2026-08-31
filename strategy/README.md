# Strategy log

Everything we have learned from real leaderboard games, kept in a form that survives
being re-run.

```
strategy/
├── README.md      this file
├── INDEX.md       auto-generated archetype index
├── LOSSES.md      post-mortem per loss: what happened, why, what to change
└── opponents/     one dossier per opponent archetype
```

## How it works

`tools/scout.py` reads downloaded replays, fingerprints every player, buckets them into
archetypes, and writes one dossier per archetype. **A repeat sighting of the same
archetype updates the existing file** rather than making a new one — that is what keeps
this from turning into a pile of one-off notes.

Each dossier has two halves, split by a marker line:

- **above the marker** — regenerated from replay data every run (build order, tile
  composition, what they sold, our record against them)
- **below the marker** — hand-written counter-strategy, **preserved across runs**

So refreshing the data never destroys the thinking.

## Workflow after each batch of ladder games

```bash
kaggle competitions submissions kaggriculture            # get your submission id
kaggle competitions episodes <SUBMISSION_ID>             # list its games
kaggle competitions replay <EPISODE_ID> -p ./replays     # ~15-31 MB each
python tools/scout.py --dir replays                      # refresh all dossiers
python tools/analyze_replay.py replays/episode-<ID>-replay.json   # single-game detail
```

Then hand-write two things:

1. The **counter-strategy** in the archetype dossier (below the marker).
2. A **post-mortem** in `LOSSES.md` for any loss — cause, fix, and how to beat them.

## Focused studies

- [`number_1_ideas/`](number_1_ideas/) — forensic study of Wufang Hong's stable
  number-1 route in episode 90787255, why Ueddy beat it, and ranked counter ideas.

## A measurement warning

`SELL` orders in a replay are *requests*, not fills. The engine only sells what is
actually in the shed. Several agents re-issue an oversized order every turn, so counting
requests reported one opponent as selling 8,700 strawberries in a season where ~300 is
the realistic ceiling.

`scout.py` therefore measures sales from the **shed emptying** (minus `PICKUP`s), which
is the truth. If you write your own analysis, do the same — the request numbers are
worse than useless, they are confidently wrong.
