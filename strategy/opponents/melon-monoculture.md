# Opponent archetype: `melon-monoculture`

Nearly all tiles in melon, almost no livestock, often never buys land. Rides the melon price and converts to wheat once melons expire.

**Sightings:** 2 — Non-veg plants, OpenBuilder

**Scores seen:** $40,059 high / $37,598 low / $38,828 mean

**Our record vs this archetype: 0W-2L**


## What they build

| metric | value (median across sightings) |
|---|---|
| peak hands | 7 |
| total hires | 204 |
| land purchases | 0 (days []) |
| movement % of actions | 37.5% |
| PASS % of actions | 38.4% |

**Peak tile composition (median):**

| asset | tiles |
|---|---:|
| WHEAT | 21 |
| CARROT | 1 |
| TOMATO | 1 |
| STRAWBERRY | 0 |
| MELON | 22 |
| GOOSE | 0 |
| COW | 0 |

**Day-0 opening (median):** TOMATO 1, MELON 19


## What they sell

| product | units | ~revenue |
|---|---:|---:|
| WHEAT | 105 | $4,797 |
| CARROT | 2 | $62 |
| TOMATO | 8 | $598 |
| STRAWBERRY | 2 | $559 |
| MELON | 156 | $24,264 |
| EGG | 14 | $742 |
| MILK | 8 | $2,246 |

## Games

| episode | their score | our score | result |
|---|---:|---:|---|
| 90686788 | $37,598 | $23,708 | LOSS |
| 90687466 | $40,059 | $34,348 | LOSS |

<!-- NOTES: hand-written below this line, preserved across runs -->
## How to beat it

0W-2L, but both losses were v1 and both were execution failures rather than a strategic
loss. See `../LOSSES.md` Losses 2 and 3.

**Their ceiling is low (~$40k)** and they idle a quarter of their actions (25.9% `PASS`).
v2 scores $65k locally, which should clear this comfortably.

1. **Melon is the contested resource.** Both farms harvest melon around day 10-12. Melon
   uses an `sq` glut curve, so whoever sells first takes the steep, valuable part of the
   curve. Sell ours a turn or two ahead of theirs.
2. **They never buy land.** They are capped at 25 tiles while we run 75. Simply filling
   our board wins this matchup on volume.
3. **They carry almost no livestock**, so milk, wool and fertilizer are all uncontested.

## Why we lost / won

**Loss (episode 90687466, v1, $34,348 vs $40,059).** 9 melon tiles to their 19, land
bought on days 12 and 14 instead of 7 and 11, 400 actions (10.9%) wasted on `PICKUP`,
22 tiles left to weed.

**Loss (episode 90686788, v1, $23,708 vs $37,598).** Same archetype, same cause. Two
losses to one archetype from one root cause is what promoted "fill the farm" to the top
of the fix list.
