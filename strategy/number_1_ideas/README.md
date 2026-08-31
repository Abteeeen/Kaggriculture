# Number 1 ideas: Wufang Hong, episode 90787255

This folder is a forensic study of the policy used by Wufang Hong while ranked
number 1 on the Kaggriculture leaderboard on 8 August 2026. The source replay is
[episode 90787255](https://www.kaggle.com/competitions/kaggriculture/leaderboard?submissionId=55312591&episodeId=90787255).

## Headline findings

1. This is a stable, almost certainly open-loop route. All 719 field decisions
   are identical to Wufang's earlier winning episode 90689237. Of all 719 full
   actions, 718 are identical. The only change is the order of three terminal
   sell orders on step 719.
2. The route builds the known 75-tile premium basin: 12 opening melons, 42
   strawberries, 8 cows, 6 sheep, and late wheat. It buys land on days 7 and 11.
3. Its real strength is execution. Movement is 43.8% of unit actions, materially
   below the 47.2% measured in Wufang's older v22-like losing route.
4. Wufang lost this game by only $474: $113,768 to Ueddy's $114,242. Ueddy used
   essentially the same asset basin but a different route and market controller.
5. Ueddy's conspicuous wheat cycling is real, but copying it blindly is the wrong
   lesson. Sixteen clean, equal-quantity cycles moved 714 units for only $47 of
   direct profit. Ueddy's full wheat edge came from extra net wheat production,
   timing, and shared-market positioning, not a large free-money exploit.
6. The best counter remains an adaptive 100-tile route, premium-sale front-running,
   weed repair, and dynamic liquidation. We should not become another copy of the
   75-tile mirror.

## Files

- [WUFANG_PLAYBOOK.md](WUFANG_PLAYBOOK.md) — full build order, labor profile,
  routing style, market schedule, strengths, and weaknesses.
- [WHY_UEDDY_WON.md](WHY_UEDDY_WON.md) — exact coin reconciliation and an engine-
  verified explanation of the wheat behavior.
- [IDEAS_TO_BEAT_NUMBER_1.md](IDEAS_TO_BEAT_NUMBER_1.md) — ranked counter ideas
  and the experiments required before changing the submission.
- [EVIDENCE.md](EVIDENCE.md) — replay identity, hashes, reproduction procedure,
  and evidence limitations.

## Evidence boundary

This study reconstructs what the two agents did in one public replay. It cannot
recover their source code or prove how they would respond to every unseen state.
The exact cross-episode action match is strong evidence of a fixed route, but
claims about the author's intent are labelled as inference.

The 31.9 MB raw replay is kept locally at
`replays/episode-90787255-replay.json`. The `replays/` directory is intentionally
gitignored; the public Kaggle episode is the durable source.
