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

## Mine the replays first — it beat everything else we tried

Downloading one episode and dissecting it was worth more than every local experiment
combined. It took us from 6/20 to 19/20 against the dumper in a single change.

```bash
kaggle competitions episodes <THEIR_SUBMISSION_ID>     # ids are on the leaderboard page
kaggle competitions replay <EPISODE_ID> -p ./replays   # ~31 MB each
python tools/analyze_replay.py replays/episode-<ID>-replay.json
```

Do this regularly — the meta moves. Note the daily bulk episode datasets are ~21 GB
each, so pull individual replays instead.

## Week 1 — close the gap to the meta build

We are at ~$65k; the leaders are at $121–126k. The gap is *not* action efficiency (they
spend more of their budget walking and idling than we do). It is reaching the meta shape
on schedule and running it cleanly:

1. **Hit the build curve on time.** Trace our game with `tools/inspect_game.py` and diff
   the day-by-day composition against a replay. The leaders hold STRAWBERRY 42 / COW 8 /
   SHEEP 6 / MELON 12 / WHEAT 7 from day 12, and buy land on days 7 and 11. Every day we
   lag that curve compounds.
2. **Use `FERTILIZE`** — 84 uses per season in the meta build, zero for us.
3. **Late-game conversion.** They replant expired strawberry tiles as wheat from day 21
   and finish with ~35 wheat tiles. We finish with weeds.
4. **Feed logistics at 14 head.** They buy ~265 wheat across the season. Our herd cap and
   feed reserve were tuned for a much smaller flock — re-sweep `HERD_SLACK`,
   `FEED_BUFFER_DAYS` and `FEED_PER_HEAD` now that the target herd has doubled.

**Deprioritised:** routing/movement. We spend ~45% of actions walking and had this as the
top item; the replays show the leaders at 43.8% movement plus 15.7% PASS. It is not what
separates us. Revisit only after the build curve is matched.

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
