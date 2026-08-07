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
you sell it.** Most agents will harvest a big strawberry patch, dump it, and collect
$5/unit. The counter is boring and enormously profitable — sell two a day.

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

## 8. What the measurements said about section 1 — read this before trusting it

Section 1 is the theory. When we actually built the reserve-price policy and measured
it, **it did not pay**, and the reason is instructive.

Our agent beats `starter` 20/20 (mean $45.4k vs $3.5k). But against
`baselines/dumper.py` — same farming code, no selling discipline at all, just dump
everything every turn — it **loses 14 of 20 games** ($38.2k vs $40.2k mean).

The reserve price never binds. It only starts refusing sales above ~118 melons or ~40
milk; our agent produces about 50 melons and 25 milk in a season. So the discipline
buys nothing, while holding stock costs *cash velocity* — money tied up in unsold
produce is money not compounding into the next melon seed. Hoarding wheat as feed cost
~$6k of mean score on its own; dropping the wheat reserve to zero raised our mean from
$32.4k to $38.2k and the floor from $15.5k to $29.1k.

The lesson generalises: **selling discipline only matters once your production is big
enough to move the price.** Below that, liquidity wins. The reserve logic is correct and
worth keeping — it will start earning as soon as the production gaps below are closed —
but it is not a substitute for growing more.

Beating the dumper is the top open problem, and it is a production problem, not a
trading one.

## 9. Where our agent stands, and what is left

- vs `starter`: **20/20**, mean $45.4k, median $46.1k, min $35.9k
- vs `baselines/dumper.py`: **6/20**, mean $38.2k vs their $40.2k

Both a long way below the ~$97k the allocator says is available. Known gaps, in rough
order of expected value:

1. **Movement is ~45% of all actions.** Units pick jobs greedily by value/distance and
   criss-cross the farm. Partitioning the board into per-unit regions with a serpentine
   sweep is the single biggest available win; the layout should also cluster animals
   (4 actions per tile, no travel between them) near the shed.
2. **Expansion is still net-negative.** Games where the agent buys all four quadrants
   score *worse*, because 7–8 hands cannot service 100 tiles and idle tiles grow weeds.
   Fix routing first, then loosen `LAND_MAX_EMPTY` / `LAND_MAX_WEEDS`.
3. **No second melon wave.** Replanting melon on day 11–12 is worth ~$12k and the agent
   currently does not reliably do it.
4. **`FERTILIZE` is never used.** It doubles the watering bonus for 3 days and would let
   melon cap at day 8 instead of 10, enabling a cleaner two-wave cycle. We collect
   fertilizer and sell it, but never apply it.
5. **Watering is not fully alternated.** Outside the bonus window a plant only needs
   water every other day; exploiting that frees ~30% of watering actions.
6. **No opponent modelling.** Their farm is fully visible in `obs["farms"][1 - player]`.
   You can see their melon patch and know a crash is coming three days out.
