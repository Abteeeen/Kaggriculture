# Why Ueddy beat the number 1 route

## Verdict

Ueddy won by $474 while using almost the same mature farm shape. The win was not
caused by a hidden crop or a radically larger farm. It came from a $1,179 advantage
in net product trading, partly offset by $665 of extra labor and $40 of extra seed.

The exact reconciliation is:

| component | Wufang | Ueddy | Ueddy advantage |
|---|---:|---:|---:|
| wheat net after wheat purchases | $503 | $2,267 | **+$1,764** |
| strawberry revenue | $49,894 | $48,543 | -$1,351 |
| melon revenue | $15,347 | $15,156 | -$191 |
| milk revenue | $51,800 | $52,192 | +$392 |
| wool revenue | $5,575 | $5,737 | +$162 |
| fertilizer revenue | $11,998 | $12,401 | +$403 |
| **all product net** | **$135,117** | **$136,296** | **+$1,179** |
| seed cost | $7,170 | $7,210 | -$40 |
| animal cost | $6,200 | $6,200 | $0 |
| land cost | $3,000 | $3,000 | $0 |
| hire cost | $7,979 | $8,644 | -$665 |
| starting money | $3,000 | $3,000 | $0 |
| **final money** | **$113,768** | **$114,242** | **+$474** |

Every value above comes from a replay of the recorded actions on Kaggle
Environments 1.32.6. The replayed rewards match the official episode exactly.

## Same basin, different controller

Both players converge on:

- 42 strawberries;
- 12 melons;
- 8 cows;
- 6 sheep;
- 75 unlocked tiles;
- land purchases on days 7 and 11.

Their operation counts are also close:

| measurement | Wufang | Ueddy |
|---|---:|---:|
| unit actions | 6,567 | 6,633 |
| movement share | 43.8% | 43.9% |
| PASS share | 15.7% | 15.6% |
| hires | 259 | 262 |
| peak daily hires | 14 | 14 |
| CARE | 308 | 307 |
| FEED | 303 | 300 |

The field actions are not copies: only 472 of 719 farmer-plus-hand decisions match.
The shared basin is meta convergence; the actual routes and market policies differ.

## The wheat behavior

From day 10 hour 21 through day 17 hour 18, Ueddy repeatedly makes a large wheat
purchase and sells wheat back one hour later. Most purchases occur at hours 1, 5,
9, 13, 17, or 21, followed by a sale at hours 2, 6, 10, 14, 18, or 22.

This lines up with town demand. The engine processes market actions and then removes
town demand every four engine steps. Ueddy temporarily lowers market inventory with
a buy, town demand lowers it again, and the following sale traverses a slightly more
scarce quote path. Integer-rounded prices sometimes leave a few coins.

However, this is not a large free-money exploit:

- 41 large buy-then-sell sequences bought 1,893 units and sold 1,881 units in the
  following turn. The unmatched units were retained or used for feed.
- The 16 clean sequences with exactly one equal-sized buy and one equal-sized sale
  moved 714 wheat units and earned only **$47 total**.
- A normal buy/sell round trip against an unchanged market is explicitly designed
  by the engine to net zero.

The important full-season result is that Ueddy sold 2,165 wheat units after buying
2,140, while Wufang sold 260 after buying 266. Ueddy therefore sold 31 more net
units than Wufang. Ueddy also bought four more wheat seeds and used three fewer FEED
actions, which helps explain the extra available wheat. Timing and quote selection
explain the rest of the $1,764 wheat-net difference.

The lesson is to optimize wheat as feed, production, and market inventory together.
The lesson is not to paste 2,000 units of cycling into our agent.

## How the lead changed

| end of day | Ueddy lead |
|---:|---:|
| 0 | $0 |
| 6 | $16 |
| 10 | $222 |
| 12 | $204 |
| 15 | $453 |
| 17 | $2,987 |
| 18 | $4,138 |
| 21 | **$4,483** |
| 22 | $2,039 |
| 24 | $520 |
| 27 | $542 |
| 29 | **$474** |

Ueddy's midgame market and production lead peaks on day 21. Wufang then recovers
most of it through superior premium-sale timing, especially strawberries. Wufang
sells 282 strawberries for $49,894; Ueddy sells 295 for only $48,543.

This is why the final lesson must combine production and price capture. Producing
more units can still earn less if they are dumped behind the opponent on a steep
glut curve.

## What to copy and what not to copy

Copy as ideas to test:

- town-aligned market timing;
- treating wheat inventory as both feed and a tradable buffer;
- producing a few more net wheat units without starving animals;
- maintaining a different route even inside a familiar asset basin.

Do not copy without an A/B test:

- thousands of units of wheat churn;
- extra hires merely to match Ueddy's count;
- the 75-tile basin itself;
- fixed sale quantities tied to this one opponent and seed.
