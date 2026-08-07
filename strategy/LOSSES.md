# Loss post-mortems

One entry per loss. Cause, fix, and how to beat that opponent next time.
Ladder record so far: **v1 1W–3L, v2 1W–1L**.

Scores below are ours vs theirs, taken from the downloaded replay.

---

## The single biggest error across every loss

**We modelled market saturation as if the market were a static pool we sell into.**
That model says milk dies after 39 units and strawberry after 32. The replays say
otherwise, repeatedly:

| opponent | product | units sold | realised $/unit | base |
|---|---|---:|---:|---:|
| vkhydras | MILK | 297 | **$245** | $160 |
| mixed-generalist | STRAWBERRY | 208 | **$260** | $120 |
| Wufang Hong | MILK | 213 | $172 | $160 |
| Wufang Hong | STRAWBERRY | 292 | $135 | $120 |
| OpenBuilder | MELON | 193 | $150 | $250 |

Every one of these is at or **above** base price at volumes our model says would be at
the $1 floor. The reason is town demand: once shops unlock they drain 18–24 units/day of
the premium goods, so the pool refills faster than we sell into it. Prices *rise* all
season for milk, wool and strawberry.

Consequence: we planted 2 strawberry tiles where the meta plants 42, and ran 4 cows
where a $99k opponent ran 18. **Almost every loss traces back to this one modelling
error making our farm too small and too timid.**

---

## Loss 1 — vkhydras (livestock-heavy) · $37,325 vs **$99,899** · v1

The most instructive loss. They out-earned us 2.7×.

**What they did:** 18 cows. Sold 297 milk for **$72,844** — 73% of their score from one
product. Plus 320 fertilizer ($16k, a free by-product of the herd), 108 melon ($23k).
Bought land on days 11 and 17. Only 8 hands.

**Why we lost:** we ran 4 cows against their 18, and our herd cap
(`wheat_tiles × 0.8 + slack`) was sized for a farm a third that big. We also finished the
game with 22 weeds — a third of the farm idle.

**Fix:**
- Raise the cow target substantially. Milk is the single most valuable product in the
  game and 18 head is demonstrably feedable.
- Their 18 cows need ~500 wheat over the season; they bought it. Our herd cap must
  account for *purchased* feed, not just home-grown.
- Fix the weeds — see the shared "farm does not fill" issue below.

**How to beat them:** they sell almost no strawberry (18 units all season). Milk is the
contested resource — if both of us run big herds we split a pool that only absorbs
~500 units. Take the strawberry lane they ignore, keep a cow herd big enough to claim
half the milk demand, and we out-earn them without a head-to-head milk war.

---

## Loss 2 — OpenBuilder (melon-monoculture) · $34,348 vs **$40,059** · v1

**What they did:** 16–20 melon tiles all game, **never bought land**, 1 cow, 1–2 geese.
Sold 193 melons for ~$29,016 — 72% of their score. Converted melon→wheat from day 21.
Only 6 hands, and **25.9% of their actions were `PASS`** — a deeply idle agent.

**Why we lost:** we had 9 melon tiles to their 19, bought land late (days 12 and 14 vs
the meta's 7 and 11), and burned **400 actions (10.9%) on `PICKUP`** ferrying wheat.
Then let 22 tiles go to weed.

**Fix:** more melon tiles early; earlier land; batch the wheat pickups instead of
re-fetching every trip.

**How to beat them:** their ceiling is ~$40k and they idle a quarter of their actions.
v2 already scores $65k locally. This is a beatable archetype — we lost it on execution,
not strategy. One real lever: melon harvests land ~day 10–12 for both of us, so selling
our melons a turn or two ahead of theirs takes the better half of the price curve.

---

## Loss 3 — Non-veg plants (melon-monoculture) · $23,708 vs **$37,598** · v1

Same archetype as Loss 2, same cause: too few melons, farm not filled. See above.

Recorded here to show the pattern repeating — **two losses to the same archetype from
the same root cause** is what promoted "fill the farm" to the top of the fix list.

---

## Loss 4 — Harsha Vardhan (mixed-generalist) · $72,851 vs **$96,856** · v2

First loss with the new build, and much closer — v2 scored double what v1 managed.

**What they did:** 49 strawberry tiles (208 sold for **$54,068**), 31 wheat, 12 carrot,
4 cows. 12 hands, 274 hires. Notably **32.9% `PASS`** — they waste a third of their
actions and still beat us.

**Why we lost:** we reach 42 strawberry only briefly and never hold the full 75-tile
board. They sustain ~49.

**Fix:** the "farm does not fill" issue below.

**How to beat them:** they run one-third of their action budget idle, so we do not need
to out-hire them — we need to out-*plant* them. Their weak spot is livestock (4 cows);
combining their strawberry count with vkhydras' cow count should beat both.

---

## The shared root cause: the farm does not fill

Present in every loss. Our current build reaches ~42 planted tiles around day 18 and then
decays, finishing with **52 of 75 tiles empty or weeded**. The meta holds all 75 working
from day 12 to day 21.

Confirmed *not* the cause:
- **Hiring.** Sweeping `JOB_ACTION_COST` and `HIRE_BUDGET_FRAC` upward makes it worse;
  current settings already win 10/10 against the dumper.
- **Movement efficiency.** We spend ~50% of actions walking, but the leaders spend 43.8%
  *plus* 15.7% idling and score twice as much. Action efficiency is not the gap.

Still to check, in order:
1. Is it cash — are we unable to afford seed for the tiles we own at the moment we own
   them?
2. Is it planting throughput — do we have the actions but never issue the `PLANT`?
3. Is it the tile allocator giving up, e.g. targets zeroed by a planting deadline while
   tiles sit empty?

`tools/inspect_game.py --seed 7` prints the day-by-day composition; diff it against
`strategy/opponents/strawberry-herd-meta.md` and the first day the curves diverge is the
answer.

---

## Wins, for contrast

- **Julieta Rubis (smallholder)** · $28,854 vs $7,445 · v1 — never expanded, low ceiling.
- **Harshini Reddy (mixed-generalist)** · $64,961 vs $49,328 · v2 — the new build
  comfortably clears a mid-ladder generalist.

---

## Benchmark against the Codex-extracted agents — farmbot is outclassed

Run after `research/codex_findings/` landed. 10 seeded games each, alternating seats,
`kaggle-environments` as installed in this workspace:

| opponent | our win rate | our mean | their mean |
|---|---|---:|---:|
| `agents/v22_price_impact.py` | **0/10** | $43,674 | **$176,153** |
| `agents/structured_economic_policy.py` | **0/10** | $48,301 | **$149,882** |

This settles the question of what to build on. **farmbot is not the right base.** Both
extracted agents score three to four times more and beat it in every single game.

It also invalidates our modelled ceiling. `tools/analyze.py` computes an optimum of
~$97k; v22 averages $176k and never drops below $147k. The model is not slightly
conservative, it is structurally wrong — the same static-market error documented above,
compounded. **Do not use `tools/analyze.py` numbers to justify a design decision.**
Benchmark against these two agents instead.

Note our own score *falls* against them ($44-48k here versus $65k against the dumper).
They are not merely out-earning us, they are taking market depth we were relying on.

### What this changes

1. **Base the next agent on v22 or the structured policy**, not on farmbot.
2. farmbot keeps its value as *tooling*: the arena, `scout.py`, the replay analysis, the
   engine-parity tests and the verified submission builder are all base-agnostic.
3. The strategy notes in this folder still hold — they came from replays, not from the
   broken model.
4. Re-run this benchmark after any engine change (see
   `research/codex_findings/ENGINE_CHANGE.md`); v22 is frozen against an older market
   schema and is explicitly brittle.
