# Kaggriculture — the rules that actually matter

Distilled from the engine source (`kaggle_environments/envs/kaggriculture/kaggriculture.py`),
not from the marketing copy. Where the README and the code disagree, the code wins —
everything here was read out of the interpreter or verified by driving it directly.

## The shape of the game

Two players, one 10×10 farm each, 30 days × 24 turns = **720 turns**. Most coins in
the bank at the end wins. **Unsold inventory scores zero.**

Each turn you submit:

```python
{
  "farmer": [op, *args],          # one op for the main farmer
  "hands":  [[op, *args], ...],   # one op per hired hand, in `farm["hands"]` order
  "market": [[op, *args], ...],   # up to 10 orders, processed in list order
}
```

Invalid actions are **silent no-ops**. You will not be told you did something wrong.

## The five facts that decide the game

### 1. Market actions are free

Selling, buying, hiring and buying land cost *no unit actions*. The farmer and hands
are a completely separate budget from the market queue. Trading well is pure upside.

### 2. The action budget is the real currency

One action per unit per turn. Movement costs an action, and in practice **~40–50% of
all actions are spent walking**. With 1 farmer + N hands:

| hands | cost/day | cost/season | actions/day |
|------:|---------:|------------:|------------:|
| 4  | $7   | $210    | 120 |
| 8  | $54  | $1,620  | 216 |
| 10 | $143 | $4,290  | 264 |
| 12 | $376 | $11,280 | 312 |
| 14 | $986 | $29,580 | 360 |

Hire cost is `fib(n)` for the n-th hire *that day* (1, 1, 2, 3, 5, 8, 13, 21, …) and
resets daily. Hands are nearly free up to about the 11th and brutally expensive after
the 14th. **Each `HIRE` is one market order**, so a big hiring day must be spread
across the first few turns or it crowds out the rest of the queue.

### 3. `CARE` is a 2–4× multiplier on livestock

This is the single most underused mechanic in the game. `CARE` + `FEED` on the same
day banks +1, and the entire bank is paid out on the animal's next scheduled
production. Verified by driving the engine's daily refresh over a 30-day season:

| animal | no care | with CARE | gain |
|--------|--------:|----------:|-----:|
| Goose  | 27 eggs | 56 eggs   | 2.07× |
| Cow    | 12 milk | 39 milk   | 3.25× |
| Sheep  |  9 wool | 38 wool   | 4.22× |

Steady state is `1 + interval` units per production tick, capped by `max_held`.

### 4. Glut curves differ wildly by product — and that is the whole strategy

`price(inv) = base ± amp · f(|inv − I0|)`, `I0 = 10,000`, floor $1. What matters is
the *above* (glut) side. Realised $/unit at a sustained daily sell rate, assuming the
opponent matches your volume:

| product | base | 1/day | 5/day | 20/day | 80/day |
|---------|-----:|------:|------:|-------:|-------:|
| **Wheat** | 25 | 39 | 30 | 20 | **19** |
| **Egg**   | 50 | 55 | 45 | 40 | **37** |
| Carrot    | 35 | 43 | 32 | 12 | 3 |
| Tomato    | 60 | 76 | 48 | 11 | 3 |
| Strawberry|120 | 232| 132| 15 | 5 |
| Melon     |250 | 262| 134| 26 | 7 |
| Milk      |160 | 268| 141| 14 | 4 |
| Wool      |200 | 253| 124| 21 | 6 |
| Fertilizer|100 | 93 | 70 | 22 | 6 |

Wheat and egg use a **log** glut curve with `above_target = 0.20`; they hold ~75% of
base at *any* volume. Everything else collapses. Melon and wool use `sq` with
`above_target` 3.6 and 3.2 — roughly 155 melons sold in one season drives the price to
the $1 floor and it never recovers.

The strategic consequence: **a broad portfolio sold slowly beats a big pile of one
thing**. Two strawberries a day is worth more than twenty.

### 5. The town is free price support

Shops unlock every 3 days (random, cumulative) and consume every 4 turns; the town
centre consumes every 12 turns, doubling after day 10 and quadrupling after day 20.
Late season the town removes roughly:

```
WHEAT 38  CARROT 26  TOMATO 20  STRAWBERRY 32  MELON 8
EGG 20  MILK 26  WOOL 20  FERTILIZER 0   (units/day, both players combined)
```

**Fertilizer is excluded from town demand** — a fertilizer glut never recovers.
Melon has *no* shop demand, only the town centre, but that is still enough that its
price drifts *up* all season if nobody sells.

## Calendar — the deadlines that silently kill plantings

A crop planted too late never yields. `29 − span`:

| crop | first yield | span | last useful plant day |
|------|------------:|-----:|----------------------:|
| Carrot | day 2 | 3 | 26 |
| Wheat | day 2 | 4 | 25 |
| Tomato | day 8 | 11 | 18 |
| Melon | day 10 | 12 | 17 |
| **Strawberry** | day 10 | 16 | **13** |

Animals: goose pays from day+4, sheep day+6, cow day+8. Buying a cow after day 20 is
close to setting $400 on fire.

## Traps

- **A plant's planting day counts as unwatered** (`consecutive_unwatered = 1`). Plant
  and don't water the same day → weed that night, before it ever grows.
- Outside the bonus window you only need to water **every other day**. Watering daily
  when it earns nothing wastes ~30% of your watering actions.
- **One-time crops need fertilizer to hit their listed max yield.** Wheat peaks at 4
  (not 6) and carrot at 3 (not 4) on watering alone.
- Tomato and strawberry are "ongoing" but **not indefinite** — 4 scheduled yields, then
  the plant decays into a weed.
- **Shed cap is 100 items, and end-of-day overflow is silently discarded.** Harvest
  lands in a unit's inventory and only reaches the shed at end of day; you can only
  `SELL` from the shed. So there is a one-day lag between harvesting and selling.
- **The episode's reward is recorded at `episodeSteps - 2`**, and the last end-of-day
  drop happens *after* that. Anything still in a unit's hands on the final day is
  worth nothing — walk them back to the shed and `DROP` before the buzzer.
- An animal that misses two feeds **escapes permanently**; the structure survives.
- Locked tiles are passable but no tile action works there. Hands spawn on shed-access
  tiles regardless of lock state — the first hire of each day lands on `(5,4)`, which
  is locked until you buy NE.
- Buy price is quoted at *post*-buy inventory and sell at *pre*-sell inventory, so a
  buy/sell round trip nets exactly zero. Buying wheat and selling it back is not an
  arbitrage — it just drives the price you pay up.

## Submission

`main.py` at the archive root, or a `tar.gz` with `main.py` at the root.

Two non-obvious things about the loader (`kaggle_environments/agent.py::get_last_callable`):

1. The file is `exec`'d against an empty globals dict — **`__file__` is not defined.**
   Touching it raises `NameError`, which the loader converts to `InvalidArgument`, and
   your agent scores exactly its starting money. This is easy to miss because it looks
   like a strategy failure, not a crash.
2. The loader takes **the last callable in module globals**, not a function named
   `agent`. Define your entry point last.

The loader *does* add the file's directory to `sys.path`, so a package sitting next to
`main.py` imports fine.
