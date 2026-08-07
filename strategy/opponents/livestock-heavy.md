# Opponent archetype: `livestock-heavy`

Large herd without the strawberry engine — leans on milk, wool and fertilizer income.

**Sightings:** 6 — Jeffrey Pike, Kaito Ichikawa, Kartik Garg, just_calculate, knadithyavr, vkhydras

**Scores seen:** $109,526 high / $47,892 low / $80,002 mean

**Our record vs this archetype: 1W-5L**


## What they build

| metric | value (median across sightings) |
|---|---|
| peak hands | 10 |
| total hires | 228 |
| land purchases | 2 (days [7, 9, 11, 13, 14, 16, 17, 22]) |
| movement % of actions | 54.6% |
| PASS % of actions | 8.5% |

**Peak tile composition (median):**

| asset | tiles |
|---|---:|
| WHEAT | 12 |
| CARROT | 2 |
| STRAWBERRY | 5 |
| MELON | 16 |
| COW | 8 |
| SHEEP | 10 |

**Day-0 opening (median):** WHEAT 2, MELON 2, SHEEP 2


## What they sell

| product | units | ~revenue |
|---|---:|---:|
| WHEAT | 146 | $7,160 |
| CARROT | 2 | $63 |
| STRAWBERRY | 9 | $2,604 |
| MELON | 102 | $20,626 |
| MILK | 144 | $27,746 |
| WOOL | 180 | $36,890 |
| FERTILIZER | 246 | $14,739 |

## Games

| episode | their score | our score | result |
|---|---:|---:|---|
| 90686625 | $99,899 | $37,325 | LOSS |
| 90691511 | $47,892 | $37,666 | LOSS |
| 90693836 | $61,700 | $60,460 | LOSS |
| 90695449 | $96,060 | $68,354 | LOSS |
| 90696175 | $64,938 | $159,358 | **WIN** |
| 90696270 | $109,526 | $56,730 | LOSS |

<!-- NOTES: hand-written below this line, preserved across runs -->

## How to beat it

**Our worst matchup: 1W-5L, five of our eleven real losses.** See `../LOSSES.md`.

Their score is ~80% livestock: COW 8 + SHEEP 10 = 18 head selling 180 wool at
**$205/unit** and 144 milk at **$193/unit** — both *above* base, because three
shops plus the town centre drain ~26 milk and ~20 wool a day and they never
oversupply. Plus 246 fertilizer, which 18 animals drop free.

1. **Do not fight them for milk.** ~500 units a season across both players; two
   big herds just split it. **Sheep is the better contest** — wool has only one
   dedicated shop (Yarn Store, 2x) plus the town centre, so it is thinner and
   rewards selling first.
2. **Take strawberry — they concede it completely.** 5 tiles, 9 units sold all
   season. 40+ strawberry tiles are uncontested in this matchup.
3. **Contest fertilizer before day 20.** The town never buys fertilizer, so its
   glut is permanent; whoever sells first takes the whole curve.
4. **Grow wheat rather than buying it.** They drain the wheat market buying ~500
   units of feed and push it from $25 toward $55 — our own wheat tiles are worth
   more here than in any other matchup.

## Why we lost / won

We ran 4 cows against their 18 head. Our herd cap was sized off home-grown wheat
(`wheat_tiles x 0.8 + HERD_SLACK`) while they simply buy feed, which made the
most profitable asset class in the game structurally unreachable for us.
