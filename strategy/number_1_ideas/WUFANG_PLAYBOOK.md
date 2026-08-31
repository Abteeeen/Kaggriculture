# Wufang Hong playbook

## Result and identity

| field | value |
|---|---:|
| recorded leaderboard position | number 1 at capture time |
| leaderboard score at capture | 3129.7 |
| episode | 90787255 |
| seat | 0 |
| opponent | Ueddy, seat 1 |
| seed | 1130222452 |
| result | loss, $113,768 to $114,242 |
| rating shown in replay | 3137, -7 for this episode |

The route is not a new strategy version. Compared with Wufang's winning route
from episode 90689237:

| comparison across steps 1-719 | matching steps |
|---|---:|
| farmer and hand actions | **719 / 719** |
| market actions | **718 / 719** |
| complete action | **718 / 719** |

On step 719, both versions request the same three sells. Only their order changes:

- current: wheat 2, strawberry 8, wool 3;
- earlier: wool 3, wheat 2, strawberry 8.

That repeatability across different opponents is strong evidence of an open-loop
719-action template rather than a policy that replans its spatial route.

## Strategic thesis

Wufang uses cheap melons to finance a 75-tile strawberry-and-livestock economy.
The route does not attempt to own all 100 tiles. It concentrates labor on a compact
basin, CAREs cows and sheep consistently, sells premium products at fixed windows,
then converts expiring crop space to wheat late in the season.

The key is not an exotic crop choice. It is a tightly scheduled route that reaches
the converged top-ladder asset mix with relatively little walking.

## Build order

| time | purchases and target state |
|---|---|
| day 0, hour 1 | hire 5; buy 2 cows, 2 sheep, 7 wheat seed, 12 melon seed, 5 wheat feed |
| days 0-6 | construct the opening basin, water melons and wheat, feed and CARE the first animals |
| day 7, hour 1 | first land purchase; add 2 cows and 19 strawberry seed |
| day 8, hour 1 | add 1 cow |
| day 9, hour 2 | add 1 cow |
| day 10, hour 2 | add 2 cows, 2 sheep, and 12 replacement melon seed |
| day 11, hour 1 | second land purchase |
| day 11, hour 2 | add 2 sheep and 23 strawberry seed |
| days 12-19 | operate 42 strawberries, 8 cows, 6 sheep, and the melon lane |
| days 20-29 | progressively replace exhausted crop space with wheat and liquidate inventory |

The route reaches its defining targets by day 12:

- 42 strawberry tiles;
- 12 melon tiles;
- 8 cows;
- 6 sheep;
- 75 unlocked tiles;
- no geese.

It buys 105 wheat seeds over the season, with most late seed waves occurring on
days 20-27. Strawberry purchases stop at 42 and melon purchases stop at 24 total:
12 for the opening and 12 for the replacement crop.

## Season snapshots

These are end-of-day observations from Wufang's farm.

| day | coins | hands | visible farm shape |
|---:|---:|---:|---|
| 0 | $22 | 5 | melon 12, wheat 7, cow 2, sheep 2 |
| 6 | $1,933 | 2 | opening basin unchanged |
| 9 | $3,126 | 7 | strawberry 19, melon 12, wheat 7, cow 5, sheep 2 |
| 12 | $9,831 | 7 | strawberry 42, melon 12, cow 8, wheat 7, sheep 6 |
| 15 | $15,398 | 11 | mature premium basin |
| 18 | $29,120 | 10 | mature premium basin |
| 21 | $55,756 | 12 | strawberry 42, wheat 16, cow 8, sheep 6 |
| 24 | $84,310 | 12 | wheat 31, strawberry 23, cow 8, sheep 6 |
| 27 | $100,124 | 14 | wheat 36, strawberry 17, cow 8, sheep 6 |
| 29 | $113,768 | 9 | liquidation: wheat 11, cow 8, sheep 6; many empty/weed tiles |

## Labor and routing fingerprint

| measurement | value |
|---|---:|
| unit actions | 6,567 |
| movement actions | 2,876, **43.8%** |
| PASS actions | 1,030, **15.7%** |
| hires | 259 |
| peak hires in one day | 14 |
| total hire cost | $7,979 |
| WATER | 909 |
| HARVEST | 344 |
| CARE | 308 |
| FEED | 303 |
| COLLECT_FERTILIZER | 294 |
| PLANT | 171 |
| PICKUP | 144 |
| FERTILIZE | 84 |
| DROP | 49 |

PASS is not automatically waste. Hands are hired in batches and a fixed route can
have temporarily unmatched actors. The important comparison is that this route's
43.8% movement is much better than Wufang's older v22-like route at 47.2%, while
servicing the same economic target.

The animal loop is disciplined. CARE and FEED counts are almost one-for-one across
the season, and fertilizer is collected continuously. CARE is central to the milk
and wool output; removing it would destroy the economics of this basin.

## Market schedule

Requested sell windows reveal a fixed liquidation rhythm:

| product | first requested sale | last requested sale | requested quantity | actual filled units in this game |
|---|---:|---:|---:|---:|
| wheat | day 0, hour 2 | day 29, hour 23 | 273 | 260 |
| fertilizer | day 2, hour 1 | day 29, hour 1 | 210 | 210 |
| wool | day 7, hour 1 | day 29, hour 23 | 149 | 147 |
| milk | day 9, hour 1 | day 29, hour 21 | 213 | 213 |
| melon | day 10, hour 17 | day 22, hour 1 | 144 | 144 |
| strawberry | day 17, hour 17 | day 29, hour 23 | 292 | 282 |

Requests are not fills. Oversized or repeated orders can fail when the shed does
not contain the requested quantity. The actual fill column was obtained by exact
engine replay, not by summing request payloads.

Actual product economics against Ueddy were:

| product | units bought | buy cost | units sold | sale revenue | net |
|---|---:|---:|---:|---:|---:|
| wheat | 266 | $10,198 | 260 | $10,701 | $503 |
| strawberry | 0 | $0 | 282 | $49,894 | $49,894 |
| melon | 0 | $0 | 144 | $15,347 | $15,347 |
| milk | 0 | $0 | 213 | $51,800 | $51,800 |
| wool | 0 | $0 | 147 | $5,575 | $5,575 |
| fertilizer | 0 | $0 | 210 | $11,998 | $11,998 |

The very low wool value is not a livestock failure. Both players flood a shared
quadratic-glut wool market, so late units collapse toward the price floor.

## What Wufang does well

1. **Compact execution.** It gets top-ladder production from 75 tiles without the
   movement explosion seen in weaker routes.
2. **Melon-financed expansion.** It avoids starving the farm by buying the mature
   herd too early.
3. **Consistent animal service.** CARE, FEED, and fertilizer collection are treated
   as scheduled production work, not opportunistic actions.
4. **Premium timing.** Despite selling 13 fewer strawberries than Ueddy, Wufang
   earns $1,351 more strawberry revenue because its sale timing is better.
5. **Late conversion.** Expired premium crop area is reused for wheat rather than
   watered after its useful life.

## Exploitable weaknesses

1. **The route is predictable.** The full field schedule repeats exactly across
   episodes. Its premium sale windows can be front-run or avoided.
2. **It is not weed-adaptive.** A fixed actor route can continue toward a tile whose
   state changed, losing work unless a safety layer repairs the action.
3. **It leaves 25 tiles locked.** This saves walking, but a genuinely efficient
   100-tile executor can carry more premium production.
4. **The opening bankroll is only $22.** Adversarial wheat-price pressure near its
   fixed early feed buys may make later fixed purchases fail. This must be tested;
   it is not yet proven from this replay.
5. **It follows a converged basin.** Many leaders use the same 42 strawberry / 8 cow
   / 6 sheep shape. Mirroring it turns the game into market-order variance instead
   of creating a structural edge.
