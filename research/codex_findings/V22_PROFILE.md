# Frozen v22 execution profile

This profile is calculated from the exact `_ACTIONS` payload in
`agents/v22_price_impact.py`.

## Route summary

| Metric | Value |
|---|---:|
| Route steps | 719 |
| Planned unit actions | 6,900 |
| Maximum hands | 14 |
| Movement actions | 3,260 (47.2%) |
| PASS actions | 812 (11.8%) |
| Other actions | 2,828 (41.0%) |

The route's strength does not come from a low movement percentage. It comes from
running a larger, tightly scheduled operation with substantially more total and
productive actions.

## Market-order counts

| Operation | Orders |
|---|---:|
| SELL | 344 |
| HIRE | 277 |
| BUY_PRODUCT | 248 |
| BUY_SEED | 18 |
| BUY_ANIMAL | 8 |
| BUY_LAND | 2 |

## Requested purchase quantities

| Purchase | Quantity |
|---|---:|
| Wheat product | 980 |
| Wheat seed | 92 |
| Strawberry seed | 42 |
| Melon seed | 24 |
| Cow | 8 |
| Sheep | 6 |
| Land | 2 quadrants |

There are no goose purchases in this route. This is direct counter-evidence to
the heuristic allocator's proposed 26-goose end state.

## Unit-action counts

| Operation | Count |
|---|---:|
| Movement | 3,260 |
| WATER | 922 |
| PASS | 812 |
| HARVEST | 374 |
| CARE | 322 |
| FEED | 314 |
| COLLECT_FERTILIZER | 314 |
| PICKUP | 167 |
| PLANT | 158 |
| DROP | 106 |
| FERTILIZE | 80 |
| DIG | 43 |
| BUILD_PASTURE | 14 |
| PLACE | 14 |

## Requested sale quantities

| Product | Quantity |
|---|---:|
| Wheat | 828 |
| Strawberry | 313 |
| Milk | 237 |
| Fertilizer | 233 |
| Wool | 164 |
| Melon | 144 |

These are requested quantities in the frozen plan, not verified fills in every
episode.

## Lessons to transfer, not blindly copy

1. Hire enough workers to execute the production plan; do not cap labour from a
   simplified static allocator.
2. Seventy-five well-used tiles can outperform 100 poorly serviced tiles.
3. Fertilizer is operational: v22 uses it 80 times, while Claude's farmbot never
   fertilizes.
4. Two melon purchase waves are visible in the 24 melon seeds.
5. A large herd can be profitable with planned wheat purchasing and logistics.
6. The route is brittle. Extract its layouts, ordering, and timing as features;
   do not make a 719-step open-loop script the final architecture.
