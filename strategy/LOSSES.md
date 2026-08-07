# Loss post-mortems

Every ladder game we have played, dissected. Refresh with:

```bash
python tools/scout.py --dir replays          # archetype dossiers
python tools/analyze_replay.py replays/episode-<ID>-replay.json   # one game
```

## Record across 30 games: 15W – 12L – 3 ties

| archetype | our record | their best |
|---|---|---:|
| [`livestock-heavy`](opponents/livestock-heavy.md) | **1W–5L** | $109,526 |
| [`melon-monoculture`](opponents/melon-monoculture.md) | **3W–4L** | $61,747 |
| [`mixed-generalist`](opponents/mixed-generalist.md) | 6W–1L | $96,856 |
| [`smallholder`](opponents/smallholder.md) | 4W–0L | $15,690 |
| [`strawberry-herd-meta`](opponents/strawberry-herd-meta.md) | 1W–2L–3T | $125,873 |

The first two ties, episodes 90695608 and 90696417, are our own v22 and hybrid
submissions drawn against each other, both scoring exactly $102,145 and $102,143.
The third, episode 90700956, is a public-v22 mirror against Octavi Grau. These are
useful mirror tests, but they do not measure performance against an independent
strategy.

## The finding that matters most

**Every non-mirror strategic loss belongs to farmbot (submissions v1 and v2).**
The v22 family now has one $248 mirror loss, caused by a stochastic weed preventing
one melon tile from producing; its opponent followed the public v22 route exactly.

| agent | record | score range |
|---|---|---|
| claude-v1 (farmbot) | 4W–6L | $23,708 – $52,940 |
| claude-v2 (farmbot, meta mix) | 5W–5L | $46,468 – $72,851 |
| v22 verbatim + hybrid | **3W–1L–3T** (loss/ties are mirrors) | **$91,984 – $196,556** |

## Mirror-route forensic audit — episodes 90700170 and 90700956

### Verdict: same public agent, not evidence of cheating

The similarity is real and unusually high, but it has a straightforward source.
Both opponents reproduce the public **v22 price-impact route** already embedded in
our own hybrid. That route is a hardcoded 719-decision public artifact (Kaito v21.1
lineage; route provenance `roma`, submission 55299523, episode 90473746). Anyone
using that public notebook will make the same moves. Our agent cannot treat reuse of
the same public route as evidence that an opponent copied us or observed our private
actions.

The comparison below uses every recorded action, then independently regenerates
each live decision from `agents/hybrid/v22_route.py` against that player's recorded
observation. The recorded replay contains an initial placeholder, so player-to-player
percentages use 720 records while route reconstruction uses the 719 real decisions.

| episode | opponent | result | exact full records | exact unit records | exact market records | opponent vs public v22 |
|---|---|---:|---:|---:|---:|---:|
| 90700170 | Chaitanya Sonaje | $91,984–$92,232 (loss) | 700/720 (97.222%) | 701/720 (97.361%) | 719/720 (99.861%) | **719/719 decisions** |
| 90700956 | Octavi Grau | $122,795–$122,795 (tie) | 717/720 (99.583%) | 717/720 (99.583%) | **720/720 (100%)** | **719/719 decisions** |

Our own trace also reconstructs as public v22: 718/719 decisions in episode
90700170 and 719/719 in episode 90700956. The sole non-v22 decision in the first
game is our hybrid's extra endgame `SELL WHEAT 5` at route step 706.

### Episode 90700170 — the exact cause of the $248 loss

This was not an opponent outplaying or adapting to us. Three random weeds made our
copy enter its built-in weed-repair path at recorded steps 225–230, 273–282, and
595–597. Chaitanya's copy followed the clean route.

The decisive event is completely visible:

1. At day 24, hour 14, our shed held **0 MELON**; theirs held **6 MELON**. A weed had
   prevented one of our melon tiles from completing the same route.
2. On the next turn both agents issued the identical orders `SELL MELON 6` and
   `SELL WOOL 4`.
3. Our melon order filled zero units because our shed was empty. Their six units
   filled for exactly **$248**, moving the money difference from $0 to -$248.
4. Our hybrid sold five wheat early for $255 near the end, briefly moving us $7
   ahead. The base route later sold the opponent's same five wheat, restoring the
   final -$248 difference.

Therefore the loss was decided by one stochastic weed and one missing six-unit
melon yield. The opponent did not choose a counter-action; all 719 decisions match
the public route.

### Episode 90700956 — a true mirror tie

Both players reproduced all 719 public-v22 decisions on their own observations.
All 720 recorded market lists were identical. The only player-to-player difference
was a three-turn weed-repair transaction at records 233–235 (`DIG`, then the delayed
`PLANT STRAWBERRY`, then `WATER`). It did not change final production, so both agents
finished at exactly $122,795.

### Strategic implication

This is a **public-policy collision**, not a security incident. Because our hybrid
shares v22's production route, mirror games are mostly decided by random weeds and
minor terminal inventory. The correct response is to develop a coherent alternative
route or a genuinely state-based controller that beats v22 from step 0. Reporting
these two players for cheating is not supported by these replays.

So the per-loss analysis below is really an autopsy of farmbot. It is still worth
having — the archetypes it lost to are the same ones the v22 family will meet, and
knowing their shape is what lets us counter them deliberately rather than by luck.

---

# Archetype 1 — `livestock-heavy` · 1W–5L · our worst matchup

**This is the archetype that beats us.** Five of our eleven non-mirror losses.

## What they do

| | |
|---|---|
| Peak herd | **COW 8 + SHEEP 10 = 18 head** |
| Crops | MELON 16, WHEAT 12, STRAWBERRY 5 |
| Land | 2 quadrants, bought days 7–17 |
| Labour | 10 hands peak, 228 hires |
| Efficiency | 54.6% movement, 8.5% PASS |

Season sales (median):

| product | units | revenue | $/unit | base |
|---|---:|---:|---:|---:|
| **WOOL** | 180 | **$36,890** | **$205** | $200 |
| **MILK** | 144 | **$27,746** | **$193** | $160 |
| FERTILIZER | 246 | $14,739 | $60 | $100 |
| MELON | 102 | $20,626 | $202 | $250 |
| WHEAT | 146 | $7,160 | $49 | $25 |

**~$79,000 of a ~$100,000 score comes from livestock**, and the fertilizer is a
free by-product — 18 animals drop one each per day whether or not you feed them.

Note wool and milk both realise **above base price**. This is the static-market
error again: our model said wool dies after 42 units and milk after 39. They sell
180 and 144, and the price *rises*, because three shops plus the town centre drain
~26 milk and ~20 wool a day.

## Why we lost

We ran 4 cows against their 18 head. Our herd cap
(`wheat_tiles × 0.8 + HERD_SLACK`) was sized off home-grown wheat, but they simply
**buy** their feed — v22 buys 980 wheat across a season. Our cap made the single
most profitable asset class structurally unreachable.

## How to tackle it

1. **Do not fight them for milk.** Milk absorbs ~500 units a season across both
   players. If we both field big herds we split it. Sheep is the better contest:
   wool realised $205/unit for them and only one shop (Yarn Store, 2×) plus the
   town centre demands it, so it is thinner and rewards being first.
2. **Take strawberry — they concede it entirely.** 5 tiles, 9 units sold all
   season. Against this archetype, 40+ strawberry tiles are uncontested, and
   strawberry realised $260/unit for the mixed-generalists.
3. **Contest fertilizer early.** They sell 246 units and it is the one market the
   town never drains, so a glut is permanent. Selling ours before day 20 takes the
   top of a curve they will flatten.
4. **Grow wheat, do not buy it.** They drain the wheat market buying ~500 units of
   feed, pushing it from $25 toward $55. Our own wheat tiles get more valuable in
   exactly this matchup.

---

# Archetype 2 — `melon-monoculture` · 3W–4L

## What they do

| | |
|---|---|
| Crops | **MELON 21**, WHEAT 17, CARROT 3 |
| Livestock | almost none |
| Land | often **zero or one** purchase |
| Labour | 8 hands peak |
| Efficiency | 45.2% movement, **24.2% PASS** |

Sales: **174 melons for $26,732** ($154/unit), then wheat once melons expire.

## Why we lost

Execution, not strategy — their ceiling is only ~$40–62k. We lost with 9 melon
tiles against their 21, land bought on days 12–14 instead of 7–11, 400 actions
(10.9%) burned on `PICKUP`, and 22 tiles left to weed.

## How to tackle it

1. **Melon is the contested resource and melon uses an `sq` glut curve** — the
   steepest in the game. Both farms harvest around days 10–12, so **whoever sells
   first takes the valuable part of the curve and leaves the other at the floor.**
   This is the single sharpest timing lever in the game. Sell melons a turn ahead.
2. **They idle a quarter of their actions and cap at 25–50 tiles.** Filling 75
   tiles wins on volume alone.
3. **Livestock is completely uncontested** — take milk, wool and fertilizer free.

---

# Archetype 3 — `mixed-generalist` · 6W–1L

Strawberry-first (up to 49 tiles, 208 units for $54,068) with a thin herd (4 cows)
and ~33% `PASS`. We beat these comfortably. The one loss (Harsha Vardhan, $96,856
vs our $72,851) came from failing to hold the full board.

**Counter:** out-plant rather than out-hire — they waste a third of their budget.
Their weak spot is livestock; strawberry is contested here, so sell earlier than
against a livestock or melon opponent.

---

# Archetype 4 — `strawberry-herd-meta` · 1W–2L–3T

The top-ladder build (STRAWBERRY 42, COW 8, SHEEP 6, MELON 12, WHEAT 7 on 75
tiles, $121–126k). Per the competition research the strongest public member of
this family is an **open-loop hardcoded 719-step route** — it does not react to us.

**Counter:** front-run a fixed schedule. Their strawberry yields land on days 22,
24, 26 and 28; their milk ticks every two days from ~day 10. A route sells on a
fixed cadence, so being one turn ahead of each premium sale takes the better half
of every curve.

---

# Archetype 5 — `smallholder` · 4W–0L

Never leaves the starting quadrant, caps around $7–15k. A loss here is a bug
report, not a strategy problem.

---

# Cross-cutting causes

## 1. The static-market model (the root of nearly every loss)

Modelling the market as a fixed pool says milk dies after 39 units, wool after 42,
strawberry after 32. Measured from replays:

| opponent | product | units | realised $/unit | base |
|---|---|---:|---:|---:|
| livestock-heavy | WOOL | 180 | $205 | $200 |
| livestock-heavy | MILK | 144 | $193 | $160 |
| vkhydras | MILK | 297 | $245 | $160 |
| mixed-generalist | STRAWBERRY | 208 | $260 | $120 |
| melon-monoculture | MELON | 174 | $154 | $250 |

Town demand refills the pool faster than either side drains it, so premium prices
**rise** all season. This one error made our farm too small in every dimension at
once. **Do not use `tools/analyze.py`'s numbers for any design decision.**

## 2. The farm does not fill

farmbot reaches ~42 planted tiles around day 18 and decays to **52 of 75 tiles
empty or weeded**. The meta holds all 75 working from day 12 to 21.

Ruled out by measurement:
- **Hiring** — sweeping it upward makes things worse.
- **Movement** — we spend ~50% walking; the leaders spend 43.8% *plus* 15.7%
  idling and score three times more.

Confirmed contributor, now fixed: **the atomic-PLANT bug**. `jobs.py` emitted a
PLANT job per target tile whenever a single seed existed. The engine validates
PLANT atomically per crop, so if more units requested a crop than we held seeds
for, it dropped *every* one of those requests. Whole turns of planting became
`PASS`. Seeds are now reserved during enumeration.

## 3. Herd sized to home-grown wheat only

Fixed cap made the most profitable assets unreachable. Every strong opponent buys
feed: v22 purchases 980 wheat a season, livestock-heavy ~500.

## 4. Hire pricing double-counted

`plan_hires` priced the next hire at `hires_today + len(hands) + n`; `hires_today`
already counts standing hands. A four-hand state modelled $322 for hires that
really cost $47. Fixed.

---

# What to build next

Ranked by evidence:

1. **Field a real herd — 16–18 head, feed bought not grown.** The single clearest
   difference between us and the archetype that beats us 5–1.
2. **Sell premium goods first, every turn.** Melon and wool have the steepest glut
   curves; against melon-monoculture and livestock-heavy, selling one turn earlier
   is worth more than any production change.
3. **Fill and hold 75 tiles.** Diff `tools/inspect_game.py --seed 7` against
   `opponents/strawberry-herd-meta.md`; the first day the curves separate is the bug.
4. **Take the lane each archetype concedes** — strawberry against livestock-heavy,
   livestock against melon-monoculture.
