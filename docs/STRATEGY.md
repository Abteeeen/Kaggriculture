# How to win Kaggriculture

Everything below is derived from the engine source and verified by running it.
Reproduce the numbers with `python tools/analyze.py`.

## The one-paragraph version

Kaggriculture looks like a farming game and is actually a **market-depth game with a
labour budget**. Land is cheap ($7,000 buys the other 75 tiles), hired labour is nearly
free (10 hands cost $143/day), and seeds cost tens of dollars. The only genuinely
scarce things are (a) the ~7,000 unit-actions you get in a season, roughly half of which
are eaten by walking, and (b) **the market's willingness to absorb what you produce**.
Every premium good collapses to the $1 floor if you sell it in bulk. So the winning
farm is a *diversified* one that sells a little of everything, every day, and dumps
volume only into the two products whose price curve survives it: **wheat and eggs**.

## 1. Read the glut curves before you plant anything

`price(inv) = base ± amp · f(|inv − I0|)`. The `above_func` / `above_target` pair is
the single most important table in the game:

| product | above_func | above_target | $/unit at 1/day | at 20/day | at 80/day |
|---------|-----------|-------------:|----------------:|----------:|----------:|
| Wheat | log | 0.20 | 39 | 20 | **19** |
| Egg | log | 0.20 | 55 | 40 | **37** |
| Carrot | sqrt | 0.70 | 43 | 12 | 3 |
| Tomato | sqrt | 0.60 | 76 | 11 | 3 |
| Strawberry | linear | 1.60 | 232 | 15 | 5 |
| Milk | linear | 1.60 | 268 | 14 | 4 |
| Wool | sq | 3.20 | 253 | 21 | 6 |
| Melon | sq | 3.60 | 262 | 26 | 7 |
| Fertilizer | linear | 0.40 | 93 | 22 | 6 |

Read that table as: **a strawberry is worth $232 or $15 depending entirely on how fast
you sell it.**

> **Correction — this table understates the premium goods badly.** It models selling
> into a static pool. It ignores that the town *drains* 18–24 units/day of milk,
> strawberry and wool once the shops unlock, which resets the curve continuously. The
> top agents sell **292 strawberries at ~$135 each and 213 milk at ~$172 each** — at or
> above base — volumes this table says would be at the $1 floor. Trust the replays over
> the model: run `tools/analyze_replay.py` on a downloaded episode. The qualitative
> point survives (wheat and egg are the only *unlimited* sinks), but the premium crops
> support several times more tiles than a static model suggests. Believing this table
> literally is what kept our farm too small.

Wheat and egg are the exceptions. Their log curve means 3,000 units still fetch ~75% of
base. They are the only places to put volume.

## 2. Optimise dollars per action, then dollars per tile

Which constraint binds *flips* as the farm grows, and getting this backwards is how you
build the wrong farm:

- **25 tiles (opening):** land is scarce, labour idle. Maximise value per *tile*.
- **100 tiles (end state):** premium markets are saturated and labour binds. Maximise
  value per *action*.

Value per action for one tile played all season (net of seed, feed and the ~1.6×
movement overhead):

| activity | $/action | but capped at |
|----------|---------:|---------------|
| Melon | 102 | ~9–10 tiles (market saturates ~115 units) |
| Cow | 61 | 3–4 head (milk dies after ~39 units) |
| Sheep | 53 | 5–6 head |
| Strawberry | 41 | ~22 tiles |
| Goose | 24 | unlimited — eggs never crash |
| Wheat | 16 | unlimited, and it feeds the herd |
| Tomato | 13 | ~13 tiles |
| Carrot | 12 | ~7 tiles |

Solving the two-constraint knapsack (`tools/analyze.py` sweeps the action shadow price):

| farm | mix | net |
|------|-----|----:|
| 25 tiles, 6 hands | melon 9, sheep 5, cow 4, goose 3, wheat 2, strawberry 2 | **$69k** |
| 50 tiles, 8 hands | + strawberry 14, wheat 8, tomato 4, carrot 3 | **$82k** |
| 100 tiles, 11 hands | melon 10, sheep 6, cow 4, strawberry 22, wheat 12, **goose 26**, tomato 13, carrot 7 | **$97k** |
| 100 tiles, 14 hands | same mix | $74k — labour costs $29.6k |

Two things fall out. **~11 hands is the ceiling** — the 14th hand costs $377/day and the
work does not exist to justify it. And **geese are a late-game filler, not an opening**:
they are the worst thing per action but the only thing that still pays once every other
market is saturated.

## 3. CARE is a free 2–4× on livestock

`CARE` + `FEED` on the same day banks +1, paid out in full on the next production tick.
Over a season: goose 27 → 56 eggs, cow 12 → 39 milk, sheep 9 → 38 wool. It costs one
action a day. Any agent not doing this is leaving half its livestock revenue on the
table. Harvest every 2 days (`max_held` caps unharvested product at 4–6).

Also: **every animal drops 1 fertilizer per day, free**, whether or not you fed it.
Fertilizer's base is $100 — collecting it is one of the best actions in the game until
the market saturates around 250 units. Note the town never buys fertilizer, so that
glut never recovers.

## 4. The calendar is a hard constraint

| crop | last useful plant day |
|------|----------------------:|
| Strawberry | **13** |
| Melon | 17 |
| Tomato | 18 |
| Wheat | 25 |
| Carrot | 26 |

Land bought on day 20 can only hold wheat, carrot or geese. This is why land must be
bought *early* — and why the opening has to generate cash fast.

## 5. The opening decides the game

You start with $3,000 and 25 tiles. The mistake — which cost us more than half our score
in testing — is to spend it on livestock. A sheep is $500, eats a wheat every single day
from the moment it is placed, and does not pay out for six days. Buy four of those on
day 0 and the farm is bankrupt by day 3 and the flock starves.

**Melons are the opening.** A melon seed is $80 and returns ~6 melons on day 10, worth
~$1,400 at the prices an unsaturated melon market pays. Nine melon tiles turn $720 into
roughly $12,000 by day 11 — which is what buys the land and the herd.

The ordering that worked (`ACQUISITION_ORDER` in `farmbot/planner.py`):

```
MELON → WHEAT → SHEEP → COW → STRAWBERRY → GOOSE → TOMATO → CARROT
```

Switching from a livestock-first to a melon-first opening moved our mean score from
**$9.4k to $35.9k** in a 10-game arena. It is the largest single effect we measured.

Rough plan:

- **Days 0–2** — 9 melon tiles, ~8 wheat tiles (feed, not cash), hire 4–6 hands.
  Buy livestock only with what is left after keeping a feed reserve.
- **Days 3–9** — keep everything watered; add sheep/cow as income allows.
- **Days 10–12** — melon harvest lands. Buy NE (and SW if you can). Replant melon
  immediately: a second wave planted day 12 still harvests by day 24.
- **Day 13** — last call for strawberries. Plant every tile you can afford.
- **Days 14–24** — fill remaining tiles with geese; they only need 4 days to pay.
- **Day 29** — walk every unit back to the shed, `DROP`, and liquidate. Stock in hand
  at the buzzer is worth nothing.

## 6. Size the herd to the wheat, not to the tiles

Each animal eats one wheat per day, forever. A wheat tile produces ~0.8 wheat/day. Buy
wheat instead and your own purchases drain the market — wheat climbs from $25 past $55
over a season, and a 20-head herd quietly converts the entire bank into feed.

In testing an uncapped herd produced our worst games ($3.7k, with the bank at $37 on day
27). Capping heads at `wheat_tiles × 0.8 + 6` raised the *minimum* score from $3.7k to
$21.9k. On a leaderboard that plays hundreds of games, the floor matters more than the
ceiling.

Related trap: never sell wheat you might need. Keeping the sell threshold and the buy
threshold close makes the agent oscillate — harvest pushes the shed over the sell line,
the sale drops it under the buy line, and the farm spends the season buying its own
wheat back at a rising price. We logged 4,018 wheat sold and 3,838 bought in one game
before fixing it.

## 7. Trading edges most agents will miss

- **The price curve is fully public.** `market["inventory"]` is in the observation and
  the curve is deterministic, so you can price any hypothetical order *exactly* before
  committing. `farmbot/market.py::qty_above_reserve` uses this to sell exactly down to
  a reserve price and no further. This is free money against anyone who dumps.
- **Market orders cost no actions.** Trading is pure upside; there is never a reason to
  under-use the queue.
- **The queue is capped at 10 and truncated silently.** Order matters: sells first (to
  fund the turn), then feed, then `HIRE`. We ran an entire game with *zero* hands
  because `HIRE` sat at index 11 and was dropped.
- **Each `HIRE` is one order**, so spread hiring over the first 3–4 turns of the day.
- **The shed holds 100 items and overflow is discarded**, so a big harvest day needs the
  shed cleared first. Harvest reaches the shed only at end of day, and you can only sell
  from the shed — there is a one-day lag between harvesting and banking.
- **Sell into the opponent's dump.** Both players trade into one lockstep book. When
  they crash melon you cannot fix it, but you can watch `market["inventory"]` and route
  volume to whatever they are *not* selling.

## 8. What the replays said — two of the conclusions above were wrong

We downloaded episode 90666168 (Wufang Hong $125,873 vs Azelearn $121,262, ranks 1 and
9) and dissected it with `tools/analyze_replay.py`. Both agents run an almost identical
build, which is strong evidence it is the solved meta:

```
day 0    MELON 12, WHEAT 7, COW 2, SHEEP 2          (25 tiles, bank down to $22)
day 7    buy NE                                      (50 tiles)
day 9    STRAWBERRY 19, COW 5
day 11   buy SW                                      (75 tiles)
day 12   STRAWBERRY 42, COW 8, SHEEP 6               <- final shape
day 21+  strawberries expire; convert those tiles to WHEAT
```

Season sales: strawberry 292 (~$39k), milk 213 (~$36k), wool 149 (~$33k), melon 144
(~$19k), wheat 273 (~$12k), fertilizer 210 (~$12k). ~260 hires, peaking at 14/day.
**No geese. Never the fourth quadrant.** 84 `FERTILIZE` actions.

Two things this overturned:

1. **Market saturation was badly mis-modelled.** Section 1's table said milk dies after
   39 units and strawberry after 32. They sell 213 and 292, at or above base price,
   because town demand drains the pool faster than a static model assumes. This was the
   single biggest error: it made us plant 2 strawberry tiles where the meta plants 42.
2. **Movement is not the bottleneck.** We measured 45% of our actions going to walking
   and made it the top priority. The leaders spend **43.8% on movement and a further
   15.7% on PASS** — they are *less* efficient per action than we are and score three
   times more. Action efficiency is not what separates us; the crop mix and scale are.

Adopting the observed mix took us from 6/20 to **19/20 against the dumper**, mean
$38k -> $65k, with no routing change at all.

## 9. Where our agent stands, and what is left

| opponent | win rate | our mean | their mean |
|----------|---------:|---------:|-----------:|
| `starter` | 20/20 | $45,397 | $3,500 |
| `baselines/dumper.py` | **19/20** | **$64,992** | $50,642 |

Top of the leaderboard scores **$121–126k**, so we are at roughly half. Remaining gaps,
in order of evidence-backed value:

1. **Hit the meta shape on time.** The leaders reach STRAWBERRY 42 / COW 8 / SHEEP 6 by
   day 12 and buy land on days 7 and 11. Trace our own game with
   `tools/inspect_game.py` and diff the day-by-day composition against the replay — any
   day we are behind that curve is compounding loss.
2. **Use `FERTILIZE`** — 84 uses per season in the meta build, currently zero for us.
3. **Late-game conversion.** They replant expired strawberry tiles as wheat from day 21
   and end with ~35 wheat tiles. We leave weeds.
4. **Feed logistics at 14 head.** They buy ~265 wheat from the market across the season;
   our herd cap and feed reserve are tuned for a much smaller flock.
5. **Opponent modelling.** Their farm is fully visible in `obs["farms"][1 - player]`.
   Since the meta is this uniform, you can predict an opponent's sell schedule from
   their tile counts and front-run it.
