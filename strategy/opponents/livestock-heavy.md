# Opponent archetype: `livestock-heavy`

Large herd without the strawberry engine — leans on milk, wool and fertilizer income.

**Sightings:** 1 — vkhydras

**Scores seen:** $99,899 high / $99,899 low / $99,899 mean

**Our record vs this archetype: 0W-1L**


## What they build

| metric | value (median across sightings) |
|---|---|
| peak hands | 8 |
| total hires | 196 |
| land purchases | 2 (days [11, 17]) |
| movement % of actions | 53.5% |
| PASS % of actions | 6.0% |

**Peak tile composition (median):**

| asset | tiles |
|---|---:|
| WHEAT | 8 |
| STRAWBERRY | 10 |
| MELON | 16 |
| COW | 18 |
| SHEEP | 4 |

**Day-0 opening (median):** WHEAT 8, STRAWBERRY 1, MELON 16


## What they sell

| product | units | ~revenue |
|---|---:|---:|
| WHEAT | 217 | $12,183 |
| STRAWBERRY | 18 | $5,207 |
| MELON | 108 | $23,484 |
| MILK | 297 | $72,844 |
| WOOL | 54 | $12,409 |
| FERTILIZER | 320 | $16,143 |

## Games

| episode | their score | our score | result |
|---|---:|---:|---|
| 90686625 | $99,899 | $37,325 | LOSS |

<!-- NOTES: hand-written below this line, preserved across runs -->
## How to beat it

Beat us $99,899 to $37,325 — our worst loss. See `../LOSSES.md` Loss 1.

**Their engine is milk and nothing else.** 18 cows produced 297 milk for $72,844, at an
average of $245/unit against a $160 base — the price *rose* all season because three
shops plus the town centre drain ~26 milk/day and they never oversupplied it.

1. **Milk is a shared pool of roughly 500 units a season.** If we also field a big herd
   we split it and both realise less. That is still better for us than conceding it: at
   ~$245/unit, half the pool is ~$36k.
2. **Take the lane they ignore.** They sold 18 strawberries all season. 40+ strawberry
   tiles is uncontested money against this opponent.
3. **They buy their feed** — ~500 wheat over the season. Wheat price climbs as they
   drain it, so growing our own wheat is worth more in this matchup than in others.
4. They peak at only 8 hands and spend 53.5% of actions moving, so they are not
   out-executing us. They simply own more of the best product.

## Why we lost / won

**Loss (episode 90686625, v1).** We ran 4 cows to their 18 and finished with 22 weeds.
Our herd cap was sized off home-grown wheat only, which capped us far below what is
feedable when you are willing to buy feed.
