# Opponent archetype: `strawberry-herd-meta`

The solved top-ladder build: ~42 strawberry tiles plus 8 cows and 6 sheep on 75 tiles, melons for the early bankroll, wheat late. Scores $120k+.

**Sightings:** 4 — Azelearn, Shaun Andrade, Wufang Hong, xfhdh1

**Scores seen:** $125,873 high / $80,115 low / $102,262 mean

**Our record vs this archetype: 1W-1L**


## What they build

| metric | value (median across sightings) |
|---|---|
| peak hands | 13 |
| total hires | 268 |
| land purchases | 2 (days [7, 10, 11]) |
| movement % of actions | 48.6% |
| PASS % of actions | 13.9% |

**Peak tile composition (median):**

| asset | tiles |
|---|---:|
| WHEAT | 25 |
| CARROT | 3 |
| STRAWBERRY | 41 |
| MELON | 12 |
| COW | 8 |
| SHEEP | 6 |

**Day-0 opening (median):** WHEAT 7, MELON 12, COW 2, SHEEP 2


## What they sell

| product | units | ~revenue |
|---|---:|---:|
| WHEAT | 208 | $9,154 |
| CARROT | 6 | $230 |
| STRAWBERRY | 163 | $22,601 |
| MELON | 58 | $7,192 |
| MILK | 193 | $36,090 |
| WOOL | 72 | $15,740 |
| FERTILIZER | 188 | $10,890 |

## Games

| episode | their score | our score | result |
|---|---:|---:|---|
| 90666168 | $121,262 | — | (not our game) |
| 90666168 | $125,873 | — | (not our game) |
| 90690614 | $80,115 | $46,468 | LOSS |
| 90696951 | $81,796 | $148,500 | **WIN** |

<!-- NOTES: hand-written below this line, preserved across runs -->

## How to beat it

1W-1L. The top-ladder build: STRAWBERRY 42, COW 8, SHEEP 6, MELON 12, WHEAT 7 on
75 tiles, $121-126k. Per the competition research the strongest public member of
this family is an **open-loop hardcoded 719-step route** — it does not react to us
at all, which is its one exploitable property.

1. **Front-run a fixed schedule.** Their strawberry yields land on days 22, 24, 26
   and 28 (planted day 12, `first_yield_day` 10, interval 2); their milk ticks
   every two days from ~day 10. A fixed route sells on a fixed cadence, so being
   one turn ahead of each premium sale takes the better half of every curve.
2. **Do not race them on their own build** — they reach the shape by day 12 and a
   copy that arrives later is strictly worse.
3. They never buy the fourth quadrant and never raise a goose; those lanes are
   free but low-value.

## Why we lost / won

Our own v22-family submissions belong to this archetype, which is why the record
here includes a win. farmbot never beat it.
