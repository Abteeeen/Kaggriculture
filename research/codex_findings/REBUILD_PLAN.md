# Recommended rebuild plan

## Architecture decision

Use a hybrid:

- **adaptive base:** `agents/structured_economic_policy.py`;
- **execution teacher/opponent:** `agents/v22_price_impact.py`;
- **research harness:** Claude's `tools/`, tests, engine mirror, and modular
  `farmbot` package;
- **new work:** correctness ledger, paired evaluation, spatial execution,
  opponent forecasting, and engine-version robustness.

Do not paste all three agents together. Preserve one decision authority for each
layer.

```text
observation
  -> state normalizer and invariant checks
  -> economic plan (assets, cash, feed, maturity)
  -> spatial layout and per-unit zones
  -> executable action reservations
  -> market scheduler and opponent forecast
  -> safety validator
  -> Kaggle action
```

## Phase 0 — freeze evidence

1. Tag Claude's current commit as the modular baseline.
2. Keep both extracted agents byte-identical and record their hashes.
3. Pin `kaggle-environments==1.32.5` and add a second CI job for PR 1394 while it
   remains pending.
4. Store every experiment as JSON/CSV with commit, engine, config, seeds, seats,
   opponent, status, score, action counts, and latency.

## Phase 1 — correctness before strategy

Write failing tests first, then fix:

1. atomic seed reservation;
2. hire-cost double counting;
3. global shed-pressure allocation;
4. market order priority and truncation;
5. actual fill/revenue tracing;
6. final-day deposit-and-sale feasibility;
7. loader smoke test using a packaged submission rather than direct import.

## Phase 2 — trustworthy arena

Build a stable opponent league:

1. v22;
2. structured policy;
3. Claude farmbot;
4. dumper;
5. melon rush;
6. livestock rush;
7. goose/egg volume;
8. mirror candidate;
9. replay-derived opening-book agents.

Run every seed in both seats. Optimise head-to-head win probability, not raw
coins against `starter`.

## Phase 3 — learn from v22 execution

Extract behavior rather than memorising the route:

- day/hour purchase schedule;
- target farm layout and animal clustering;
- worker count by hour/day;
- work performed per tile visit;
- wheat pickup and feeding tours;
- fertilizer timing;
- harvest/deposit/sale pipeline;
- second melon-wave timing;
- conditions under which v22 buys only two extra quadrants.

Key target: increase valuable completed work. V22's movement share is still
47.2%, so “movement below 30%” is not a sufficient success criterion.

## Phase 4 — adaptive spatial executor

Replace global greedy chasing with:

1. contiguous worker zones;
2. stable animal-service loops near shed access;
3. crop sweep routes that combine WATER/HARVEST/PLANT work;
4. explicit inventory capacities and pickup reservations;
5. seed, wheat, animal, fertilizer, and target-job reservations;
6. re-planning only on material state changes;
7. emergency overrides for starvation, weeds, shed overflow, and liquidation.

Measure dollars realized per movement action, not movement percentage alone.

## Phase 5 — opponent and market intelligence

The opponent farm is visible. Derive near-future supply from crop age, animal
stock, held yield, and shed-facing movement. Use it to:

- sell before predictable premium dumps;
- avoid planting into a future glut;
- choose which premium product gets scarce actions;
- adapt reserve prices and liquidation rates;
- select among opening books.

Start with deterministic forecasts. Reinforcement learning can come later after
the simulator and evaluation pool are trustworthy.

## Submission gates

A candidate is submission-ready only when:

1. engine-parity, loader, and safety tests pass;
2. no known atomic action over-allocation remains;
3. paired evaluation covers at least 100 seeds per important opponent;
4. the lower confidence bound is above 50% against the previous candidate;
5. it is competitive with v22 and structured policy, not just starter;
6. no unit ends with valuable inventory and no shed stock remains unsold;
7. p99 action time is safely below the one-second limit;
8. it survives both current and proposed engine variants;
9. attribution and license records are complete.

## Submission sequencing

An early experimental submission can collect real matchups and is reversible.
Label it clearly as a diagnostic baseline. Do not confuse “submit for data” with
“this is our best candidate,” and do not leave weak experiments in the final two
active slots when final scoring approaches.
