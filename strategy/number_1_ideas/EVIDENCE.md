# Evidence and reproduction record

## Replay identity

| field | value |
|---|---|
| public episode | [90787255](https://www.kaggle.com/competitions/kaggriculture/leaderboard?submissionId=55312591&episodeId=90787255) |
| teams | Wufang Hong vs Ueddy |
| seats | Wufang 0, Ueddy 1 |
| seed | 1130222452 |
| engine recorded by replay | `kaggle-environments` 1.32.6 |
| episode steps | 720 |
| official rewards | $113,768 and $114,242 |
| local raw replay | `replays/episode-90787255-replay.json` |

Canonical action hashes use SHA-256 over compact JSON for actions on steps 1-719:

| player/route | SHA-256 |
|---|---|
| Wufang, episode 90787255 | `4724c97e6c1dfa381922421f35c493f1dbcb1ac0c8387a2a9e4d2d9531af8246` |
| Ueddy, episode 90787255 | `9b89f196f6403f7b509f5aebe9f01056a51695a9c1252c343c3f36d54e7504a1` |
| Wufang, earlier win 90689237 | `9d59c1edb498ef988f00187c3a322d26a47490a071413dfeb92d49101ed512f1` |

The two Wufang hashes differ because order matters in canonical JSON. Direct action
comparison shows 718/719 complete matches and identical field decisions on all 719
steps. The only difference is the step-719 ordering of the same three sell requests.

## Reproduction

Basic player reports:

```bash
python tools/analyze_replay.py replays/episode-90787255-replay.json --player 0
python tools/analyze_replay.py replays/episode-90787255-replay.json --player 1
```

Exact transaction accounting was produced by:

1. loading the recorded actions for steps 1-719;
2. running fixed action-returning agents under the recorded configuration and seed;
3. using `kaggle-environments` 1.32.6, matching the replay metadata;
4. recording successful unit transactions at the engine's `_commit_unit` boundary;
5. recording successful HIRE and BUY_LAND money deltas;
6. confirming reproduced rewards exactly equal $113,768 and $114,242.

The engine-version check is essential. Version 1.32.5 does not reproduce this 1.32.6
episode's economics and must not be used for exact revenue attribution.

## Measurement definitions

- A unit action is one farmer or farm-hand action. Market orders are counted
  separately.
- Movement share counts NORTH, SOUTH, EAST, and WEST among unit actions.
- Requested quantity is the number written in an order.
- Filled quantity counts successful engine commits. It can be lower than requested
  due to cash, capacity, or inventory constraints.
- Product net is sale revenue minus BUY_PRODUCT cost. Seed, animal, land, and hire
  costs are reported separately.
- Cross-episode route matches compare normalized action objects, not rendered video.

## What the evidence does not prove

- One replay does not reveal source code, hidden conditionals, or behavior after a
  state that never occurred.
- A fixed replay agent cannot react to a counterfactual opponent. Local games against
  extracted routes are sparring tests, not unbiased live-ladder estimates.
- The recorded leaderboard position and score are time-sensitive and refer only to
  the capture on 8 August 2026.
- Shared asset targets do not prove cheating. Independent agents can converge on the
  same profitable basin. Exact action-level matches are much stronger evidence of a
  shared route than similar final farms; here the exact repeat is within Wufang's own
  episodes, while Ueddy's field route differs on 247 of 719 steps.
