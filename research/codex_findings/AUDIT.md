# Audit of Claude's baseline

Audited commit: `c6cc229ac525f64dcc1d1a6e675b9795fe8e3f2f`

Audit engine: `kaggle-environments==1.32.5`

Claude subsequently pushed `28fc682`, which replaces the heuristic target mix
with a 75-tile leaderboard-replay mix, adds replay analysis, and correctly
withdraws the claim that movement percentage is the main bottleneck. The
correctness and evaluation defects below were rechecked after that commit; the
atomic-seed and hire-cost bugs still exist.

## What is solid

- The repository is a real modular implementation, not placeholder prose.
- The submission entry point survives Kaggle's `__file__` and last-callable
  loader behavior.
- All 23 tests pass when Kaggriculture 1.32.5 is installed.
- The mirrored crop, animal, market, land, hiring, and shed constants match the
  installed engine.
- The documented 20-game results reproduce exactly.
- The documentation honestly reports the 6/20 loss to `baselines/dumper.py`.
- Melon-first cash generation, CARE, feed safety, queue ordering, terminal
  liquidation, and market-depth awareness are useful foundations.

## Correctness defects to fix before tuning

### 1. Atomic planting can turn every PLANT into PASS

`farmbot/jobs.py` emits one job for every target tile whenever at least one seed
exists, but it does not reserve seeds as jobs are emitted. The engine checks all
PLANT requests for a crop atomically. If three units request MELON while only two
seeds exist, all three requests become PASS.

Reproduced directly: two MELON seeds, three workers, three target tiles produced
three simultaneous `PLANT MELON` actions.

Fix: seed-budget job enumeration or an action-level reservation ledger. Add an
engine-parity regression test for partial seed inventory.

### 2. Hiring cost double-counts current hands

`farmbot/planner.py::plan_hires` prices the next hire at:

```python
farm["hires_today"] + len(farm["hands"]) + n
```

Hands are the workers already hired that day, so `hires_today` already includes
them. In a reproduced four-hand state, the next four hires truly cost $47 but
the planner modeled $322 and hired only three under its budget.

Fix: price from `farm["hires_today"] + n` only.

### 3. Shed pressure is applied once per product

The overflow count is global, but `plan_sales` can force that quantity from every
held product. Five excess shed items can therefore trigger far more than five
forced sales.

Fix: allocate one global pressure budget across products using marginal value
and upcoming harvest risk.

### 4. Sales are ranked by total proceeds, not marginal urgency

`scored.sort(reverse=True)` sorts `(total_order_revenue, item, quantity)`. A huge
low-margin staple order can outrank a smaller premium order. With the ten-order
queue, this can drop the strategically important sale.

Fix: schedule by marginal loss avoided, expiry/overflow risk, and cash need;
keep total expected revenue as a secondary signal.

### 5. Town-drain calculation is dead policy code

`plan_sales` calculates `daily_town_drain(...)` and never uses the result. The
documentation describes town-aware holding, but the live decision does not
forecast that recovery.

Fix or remove it. Dead strategic code is especially dangerous because prose and
behavior silently diverge.

## Incorrect or overstated conclusions

### “Day 13 is the last useful strawberry planting”

Day 13 is the last planting that can complete all four scheduled strawberry
yields. It is not the last planting that can produce any saleable strawberry.
Later plantings can generate partial output; whether they are worth doing depends
on price, remaining actions, route distance, and terminal deposit timing.

Use value-based terminal feasibility, not a single crop-wide cutoff described as
“unplantable.”

### “About 45% walking is the decisive leak”

Movement is expensive, but movement percentage alone is not the explanation.
The frozen v22 route contains 47.2% movement—similar to farmbot's inspected
50.5%—yet beat farmbot 20-0 by roughly $156k mean margin.

The more revealing comparison is productive capacity:

- inspected farmbot game: 3,845 unit actions, about 1,753 non-move/non-PASS;
- frozen v22 plan: 6,900 unit actions, about 2,828 non-move/non-PASS.

V22 hires harder, keeps more units active, schedules two melon waves, uses
fertilizer, and executes a much larger production plan. Improve routing, but do
not optimise the movement percentage in isolation.

### “Eleven hands is the ceiling”

The `$97k` allocator is a heuristic, not a ceiling. V22 reaches 14 hands, issues
277 HIRE orders over the season, and scored around $186k against farmbot in this
audit. The optimizer omits cash timing, exact layouts, queue congestion, random
shop paths, stateful routing, and adversarial interaction.

### “Most competitors miss CARE”

The branch contains no competitor-replay ingestion, so this population claim is
unsupported. Strong public routes already use CARE heavily. Treat CARE as table
stakes, not a secret edge.

## Evaluation defects

- Alternating seats is not paired-seat evaluation. Every seed should be run in
  both seat orders.
- Twenty games gives wide intervals and is suitable only for large effects.
- `starter` is a contract smoke test, not a strength benchmark.
- The dumper is not a perfectly isolated selling ablation because queue ordering
  and truncation also change.
- `inspect_game.py` reports requested SELL quantities, not actual fills or
  realized revenue.
- Results are embedded in prose rather than stored as versioned JSON/CSV with
  engine version, commit, config, seeds, seats, and statuses.
- The test module uses module-level `pytest.importorskip`; without the engine the
  entire suite appears as one skip, including engine-independent tests.
- There is no dependency lock or CI matrix.

## Strategic conclusion

Claude's updated code should remain in the candidate pool and retain its modular
research harness. The structured policy and v22 must also remain first-class
baselines: the former is a strong adaptive implementation and the latter is the
strongest measured execution example.
