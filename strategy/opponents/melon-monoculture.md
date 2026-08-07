# Opponent archetype: `melon-monoculture`

Nearly all tiles in melon, almost no livestock, often never buys land. Rides the melon price and converts to wheat once melons expire.

**Sightings:** 7 — Non-veg plants, OpenBuilder, SNAEHATH P, Vincent Pan, Wei Han, baolood herid, kuroneko

**Scores seen:** $61,747 high / $29,946 low / $45,313 mean

**Our record vs this archetype: 3W-4L**


## What they build

| metric | value (median across sightings) |
|---|---|
| peak hands | 8 |
| total hires | 192 |
| land purchases | 1 (days [0, 10, 11, 13, 14, 18]) |
| movement % of actions | 45.2% |
| PASS % of actions | 24.2% |

**Peak tile composition (median):**

| asset | tiles |
|---|---:|
| WHEAT | 17 |
| CARROT | 3 |
| STRAWBERRY | 1 |
| MELON | 21 |

**Day-0 opening (median):** MELON 18


## What they sell

| product | units | ~revenue |
|---|---:|---:|
| WHEAT | 92 | $4,400 |
| CARROT | 34 | $1,260 |
| STRAWBERRY | 5 | $1,118 |
| MELON | 174 | $26,732 |

## Games

| episode | their score | our score | result |
|---|---:|---:|---|
| 90686788 | $37,598 | $23,708 | LOSS |
| 90687466 | $40,059 | $34,348 | LOSS |
| 90689089 | $57,733 | $38,077 | LOSS |
| 90689913 | $48,111 | $52,940 | **WIN** |
| 90692342 | $61,747 | $34,680 | LOSS |
| 90694760 | $29,946 | $36,399 | **WIN** |
| 90695557 | $41,994 | $43,633 | **WIN** |

<!-- NOTES: hand-written below this line, preserved across runs -->

## How to beat it

3W-4L. Their ceiling is only ~$40-62k, so every loss here was execution.

21 melon tiles selling 174 melons for ~$26,732, almost no livestock, often zero
or one land purchase, and **24.2% of actions idle on `PASS`**.

1. **Melon uses an `sq` glut curve — the steepest in the game — and both farms
   harvest around days 10-12.** Whoever sells first takes the valuable part of
   the curve and leaves the other near the floor. This is the sharpest timing
   lever available anywhere in this game. Sell melons a turn ahead of theirs.
2. **They cap at 25-50 tiles and idle a quarter of their budget.** Filling 75
   tiles wins on volume alone.
3. **Livestock is completely uncontested** — milk, wool and fertilizer are free.

## Why we lost / won

Losses came with 9 melon tiles against their 21, land bought days 12-14 instead
of 7-11, 400 actions (10.9%) burned on `PICKUP` ferrying wheat, and 22 tiles left
to weed. Nothing here is a strategic loss.
