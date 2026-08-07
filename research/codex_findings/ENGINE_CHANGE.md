# Engine-version risk

## Current public package used in the audit

`kaggle-environments==1.32.5` matches the constants and pricing tests in Claude's
branch. Under this engine, the town center consumes every 12 turns and scales to
2x after day 10 and 4x after day 20. Shops unlock without replacement.

## Announced proposal

Official pull request:

https://github.com/Kaggle/kaggle-environments/pull/1394

The proposal changes three economically important rules:

1. town-center demand stays at 1x all season;
2. the town center buys once per day instead of twice;
3. shops unlock with replacement, capped at eight instances.

This means late-season market recovery becomes weaker and the realized value of
holding versus dumping changes. Duplicate shops also make seed-to-seed product
demand more variable.

## Impact on this repository

- `farmbot/market.py::daily_town_drain` models the old center schedule.
- The result of that function is currently unused by `plan_sales`, so live
  farmbot behavior is less affected than its comments imply.
- `tools/analyze.py` uses the first `N` entries of the `SHOPS` dictionary instead
  of sampling actual unlock paths. Its price table and `$97k` mix are therefore
  not robust under either random old shops or replacement-based new shops.
- The structured policy models the old town schedule too, but reads custom
  market price parameters from observations.
- V22 was frozen around the 1.32.4 market schema and is intentionally brittle.

## Required policy

Every benchmark must record an engine package/commit. Until the PR is resolved,
run the candidate against both:

- current official 1.32.5;
- the proposed town-rebalance branch.

Do not hard-code one expected shop order in the optimizer. Sample shop paths and
evaluate policies on a distribution of town demand.
