# Ideas to beat the number 1 route

These ideas are ranked by expected value and evidence strength. They are experiments,
not permission to replace the live agent after one attractive replay.

## 1. Keep the adaptive 100-tile production edge

Do not mirror Wufang's 75-tile basin. The current `agents/adaptive_counter/` route
was derived from the recorded 100-tile counter and adds weed repair, price-impact
ordering, hand-count alignment, and terminal liquidation.

Existing local evidence:

- 92 wins and 8 losses over 100 fresh, seat-alternated seeds against the current
  v22-derived hybrid, mean margin +$7,623;
- 4 wins in 4 fresh seeds against the Wufang winning trace, mean margin +$5,813;
- 4 wins in 4 fresh seeds against Wufang's older losing trace.

These are sparring results against recorded routes, not a live-ladder guarantee.
The production architecture should remain the base while we improve its market layer.

## 2. Front-run the fixed premium sale schedule

Wufang repeats the same action route across episodes. Build a state-based scheduler
that recognizes the public market signature and moves our premium sells one turn
ahead of predictable Wufang windows:

- melon pressure begins around day 10 hour 17;
- strawberry pressure begins around day 17 hour 17;
- milk and wool have fixed early-day sale clusters;
- step 719 is a known final liquidation collision.

The implementation must use public observations such as day, hour, market inventory,
price, and our shed. It must not use opponent name, episode id, private inventory, or
team id. If the price is already damaged, delay or choose the product with the highest
marginal value instead of blindly front-running.

Acceptance gate: improve mean margin against both Wufang traces and at least three
other archetypes over seat-alternated seeds. Reject if it only overfits Wufang.

## 3. Build a small, principled wheat controller

Test three variants:

1. no speculative wheat cycle;
2. town-aligned equal-quantity cycles with a cash reserve and capacity guard;
3. a controller that buys only for forecast feed demand and sells genuine surplus.

The controller should calculate the exact unit-by-unit quote path before ordering.
It should never prevent a land, seed, animal, or hire purchase and should stop when
the expected rounded gain is negligible.

Why this is third, not first: Ueddy's 16 clean cycles earned only $47. The larger
wheat advantage came from 31 additional net units and timing. Production and feed
planning matter more than churn.

Acceptance gate: paired A/B evaluation on at least 200 seeds with alternating seats.
Require a positive mean delta and no material increase in purchase failures.

## 4. Attack the fixed route's $22 opening safely

Wufang finishes day 0 with only $22 and follows fixed wheat purchases. A counter may
be able to buy wheat immediately before Wufang's feed orders, raising its purchase
price enough to cause a later fixed order to fail.

This is only a hypothesis. Test it in isolation because aggressive wheat buying can
also starve our own opening or hand Wufang better sell prices. The attack should be
enabled only when the resulting counterfactual budget is positive for us.

Acceptance gate: reproduce the intended Wufang purchase failure on multiple seeds,
then show that our final score improves after paying for the manipulation.

## 5. Preserve routing efficiency while adding closed-loop repair

Wufang's 43.8% movement rate is a genuine strength. More land is valuable only if
our executor avoids walking away its production advantage.

Keep these safety layers:

- replace an invalid action with useful work at the actor's current tile;
- clear or route around random weeds;
- map actions to live hand count rather than a fixed actor list;
- avoid watering expired crops;
- prioritize CARE/FEED when an animal is at risk;
- turn unused final market slots into valid liquidation orders.

Track movement percentage, invalid or ineffective actions, CARE completion, and
revenue per unit action as first-class evaluation metrics.

## 6. Use a public-state opponent-style classifier

The agent does not need names to recognize a route family. Build a small online
classifier from public signals:

- market inventory deltas by product;
- repeated sale hours;
- land-unlock timing, if publicly observable;
- early wheat scarcity and melon glut patterns;
- whether large wheat buys return one hour later.

The classifier selects among a few safe market policies, not a different hardcoded
719-step route for each person. Fall back to the general policy when confidence is
low.

## 7. Optimize the endgame as a constrained liquidation problem

The final ten market slots are valuable. Rank each possible sell by the sum of its
unit-level quote path, include likely opponent pressure, and reserve slots for items
that would otherwise remain unsold. Test order permutations because both players'
same-index orders are quoted before being committed.

Wufang changed only the order of its three final sells between two otherwise identical
episodes. That is evidence that terminal ordering is worth attention, although one
replay cannot quantify the improvement.

## Evaluation protocol

Every candidate must pass all of these before submission:

1. run deterministic unit and engine-parity tests;
2. run paired seeds with both seat orders;
3. compare final money, win rate, mean margin, movement, CARE/FEED completion,
   failed purchases, and unsold end inventory;
4. test against Wufang's stable route, Ueddy's route, the hybrid, the dumper, and
   several non-meta archetypes;
5. retain attribution for public replay-derived routes;
6. submit only after the improvement survives fresh seeds not used during tuning.

The next concrete experiment should be premium-sale front-running on top of the
existing adaptive counter. It targets Wufang's strongest demonstrated behavior while
preserving our structural 100-tile edge.
