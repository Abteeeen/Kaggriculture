# Roadmap to a top-10 finish

Entry deadline **23 September 2026**. Prize pool $50,000; **top 10 each win $5,000**, so
the goal is a top-10 placing, not first place — consistency beats variance.

The measurement loop is the whole job:

```bash
python tools/arena.py farmbot starter --games 20   # does the change help?
python tools/inspect_game.py --seed <worst seed>   # why did that game collapse?
python tools/sweep.py --games 8 KNOB=a,b,c         # tune it
```

Always report **mean, median and min**. A change that lifts the mean while dropping the
floor is usually a loss on a leaderboard that plays hundreds of games.

## Now — get on the board

Submit the current agent today. It beats `starter` 100% of the time, and a live
submission starts collecting real opponents' replays, which are worth more than any
amount of local self-play.

```bash
tar -czf submission.tar.gz main.py farmbot/
kaggle competitions submit kaggriculture -f submission.tar.gz -m "baseline: melon opening + reserve-price selling"
```

Then pull what the leaderboard is doing:

```bash
kaggle competitions leaderboard kaggriculture -s
kaggle competitions submissions kaggriculture          # note your submission id
kaggle competitions episodes <SUBMISSION_ID> -v
kaggle competitions replay <EPISODE_ID> -p ./replays
kaggle competitions logs <EPISODE_ID> 0 -p ./logs
```

There is also a public [episodes dataset](https://www.kaggle.com/datasets/kaggle/kaggriculture-episodes-index)
— every finished game leaves a full replay with both players' observations and actions,
turn by turn. Mining the top agents' replays for what they plant and when they sell is
the highest-information thing available.

## The benchmark that matters

`baselines/dumper.py` runs the same farming code with no selling discipline at all and
currently **beats farmbot 14–20 games out of 20**. Beating it is the acceptance test for
every change below — `starter` is far too weak to tell you anything.

```bash
python tools/arena.py farmbot baselines/dumper.py --games 20
```

The reason it wins is worth internalising: our reserve price never binds, because we
never produce enough of any premium good to move its market. So withholding stock buys
nothing and costs cash velocity. **Every item below is about producing more, not trading
better** — the trading edge only switches on once volume is there.

## Week 1 — fix execution, not strategy

The strategy is roughly right; the execution wastes about half the action budget. In
expected-value order:

1. **Routing (biggest win).** ~45% of all actions are movement. Replace greedy
   value/distance job picking with a per-unit spatial partition and a serpentine sweep:
   assign each unit a contiguous block of tiles, walk it once, do every job on a tile
   before stepping off. Animals need 4 actions per tile with zero travel between them —
   cluster them near the shed so the daily wheat pickup is short.
   *Target: movement under 30%.*
2. **Make expansion pay.** Today, games where the agent buys all four quadrants score
   *worse* — 7–8 hands cannot service 100 tiles and idle land grows weeds. Once routing
   is fixed, loosen `LAND_MAX_EMPTY` / `LAND_MAX_WEEDS` and re-sweep. The allocator says
   50 tiles is worth $82k and 100 tiles $97k, so this is a large chunk of the gap.
3. **Second melon wave.** Replanting melon on day 11–12 still harvests by day 24 and is
   worth roughly $12k. The agent does not currently do this reliably.
4. **Alternate-day watering.** Outside the bonus window a plant only needs water every
   other day. Frees ~30% of watering actions for free.

## Week 2 — sharpen the economics

5. **Use `FERTILIZE`.** We collect fertilizer and sell it but never apply it. It doubles
   the watering bonus for 3 days; melon caps at day 8 instead of 10, which makes a clean
   two-wave melon cycle fit comfortably. Compare selling a fertilizer (~$40–90 once the
   market softens) against applying it.
6. **Smarter sell scheduling.** The current reserve-price rule is good but static.
   Better: forecast the town's daily drain from `town["unlocked_shops"]` (we already
   compute it in `market.daily_town_drain`) and solve for the sell schedule that
   maximises revenue over the remaining days, given known future harvests.
7. **Endgame liquidation.** Verify nothing is stranded. Unsold stock and anything still
   in a unit's hands at `episodeSteps - 2` scores zero.

## Week 3–4 — play the opponent

8. **Opponent modelling.** Their farm is fully visible in `obs["farms"][1 - player]`.
   Count their melon tiles and you know a crash is coming three days out — sell into it
   first. Watch `market["inventory"]` deltas to infer what they are dumping and route
   your own volume elsewhere.
9. **Denial.** Both players share one book. If they have committed 20 tiles to
   strawberry, selling yours early is worth more than holding for a price that is about
   to vanish. This is the main genuinely adversarial lever in the game.
10. **Robustness.** Play against a pool, not just `starter`: a dumper, a melon rusher, a
    goose farm, a mirror of yourself. Add them under `baselines/`. An agent tuned only
    against `starter` is overfit to an opponent that never appears on the leaderboard.

## Week 5–6 — search and polish

11. **Local search over the opening.** The first 3 days determine most of the outcome
    and the space is small (how many melon tiles, when to buy land, first animal). A
    scripted search over opening books, evaluated on 30+ seeds, is cheap and likely
    worth several thousand dollars of score.
12. **Watch the clock.** `actTimeout` is **1 second per turn**. The current agent uses
    ~4ms, so there is enormous headroom for search — but any per-turn rollout must stay
    inside it, and `runTimeout` caps the whole episode at 1200s.
13. **Freeze early.** Submit the final candidate several days before 23 September and
    let it accumulate leaderboard games. Rating needs games to converge.

## Things to check that we have not

- Does `kaggriculture_beginner` (a second env in the same repo) share the leaderboard or
  is it a separate practice track?
- Confirm the daily submission limit and how many agents can be active at once.
- Verify behaviour when the opponent errors out mid-episode.
- `marketParams` can be overridden at episode creation — confirm the competition uses
  defaults, and use overrides locally to stress-test (e.g. a world where wool does not
  crash) so the agent is not brittle to a rules patch.
