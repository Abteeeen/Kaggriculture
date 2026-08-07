# Opponent archetype: `strawberry-herd-meta`

The solved top-ladder build: ~42 strawberry tiles plus 8 cows and 6 sheep on 75 tiles, melons for the early bankroll, wheat late. Scores $120k+.

**Sightings:** 2 — Azelearn, Wufang Hong

**Scores seen:** $125,873 high / $121,262 low / $123,568 mean


## What they build

| metric | value (median across sightings) |
|---|---|
| peak hands | 14 |
| total hires | 260 |
| land purchases | 2 (days [7, 11]) |
| movement % of actions | 43.6% |
| PASS % of actions | 15.8% |

**Peak tile composition (median):**

| asset | tiles |
|---|---:|
| WHEAT | 38 |
| STRAWBERRY | 42 |
| MELON | 12 |
| COW | 8 |
| SHEEP | 6 |

**Day-0 opening (median):** WHEAT 7, MELON 12, COW 2, SHEEP 2


## What they sell

| product | units | ~revenue |
|---|---:|---:|
| WHEAT | 208 | $9,154 |
| STRAWBERRY | 188 | $22,601 |
| MELON | 48 | $1,800 |
| MILK | 150 | $24,972 |
| WOOL | 72 | $15,740 |
| FERTILIZER | 188 | $10,890 |

## Games

| episode | their score | our score | result |
|---|---:|---:|---|
| 90666168 | $121,262 | — | (not our game) |
| 90666168 | $125,873 | — | (not our game) |

<!-- NOTES: hand-written below this line, preserved across runs -->
## How to beat it

We have not played this archetype yet — it is the top of the ladder (ranks 1 and 9,
$121-126k). Both sightings run a near-identical season, which is itself the weakness:
per the competition research, the strongest public agent of this family is an
**open-loop hardcoded 719-step route**. It does not react to us.

Levers, in order of promise:

1. **Front-run their sell schedule.** Their strawberry yields land on days 22, 24, 26
   and 28 (planted day 12, `first_yield_day` 10, interval 2). Their milk ticks every
   2 days from ~day 10. A fixed route sells on a fixed cadence, so we can be one turn
   ahead of every one of their premium sales and take the better half of the curve.
2. **Contest the lane they under-serve.** They sell almost no melon after the opening
   and no eggs at all.
3. **Do not race them on their own build.** Copying it makes us the slower copy: they
   reach the shape by day 12 and we do not.

## Why we lost / won

No games against this archetype yet. Re-run `tools/scout.py` once we meet one.
