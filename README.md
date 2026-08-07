# Kaggriculture

Agent and analysis toolkit for the [Kaggriculture](https://www.kaggle.com/competitions/kaggriculture)
simulation competition (Kaggle × Google, $50,000 pool, top 10 win $5,000 each,
entry deadline **23 September 2026**).

Two agents each run a 10×10 farm for one 30-day season (720 turns). You plant, water,
harvest, raise livestock, hire day labour and trade into a shared dynamic market. Most
coins in the bank at the end wins. Head-to-head, live leaderboard.

**Start here:** [`docs/STRATEGY.md`](docs/STRATEGY.md) — what actually wins, with the
numbers. [`docs/GAME_RULES.md`](docs/GAME_RULES.md) — the mechanics that matter, read
out of the engine source rather than the rules page.
[`strategy/`](strategy/README.md) — opponent dossiers and loss post-mortems built from
real leaderboard replays.

## The short version

The game looks like farming and is really about **market depth under a labour budget**.
Land is cheap, hands are nearly free, seeds cost tens of dollars — the scarce things are
the ~7,000 unit-actions in a season (half of them spent walking) and the market's
appetite for what you grow.

Every premium good collapses to the $1 floor if you sell it in bulk. A strawberry is
worth **$232 or $15** depending only on how fast you sell it. Wheat and eggs use a log
glut curve and hold ~75% of base at *any* volume — they are the only place to put
volume. So: sell a little of everything every day, dump only eggs and wheat, and never
let a premium market see a big order.

Three findings that moved our score most:

- **Melons are the opening, not livestock.** $80 of seed returns ~$1,400 on day 10.
  Buying sheep and cows first starves the farm. Mean score $9.4k → $35.9k.
- **`CARE` is a 2–4× multiplier** on every animal, for one action a day.
- **Size the herd to your wheat tiles.** An uncapped herd converts the bank into feed;
  capping it raised our *worst* game from $3.7k to $21.9k.

And two that did **not** survive contact with the leaderboard replays:

- **"Premium markets are shallow, so sell slowly."** Half right. Modelling the market as
  a static pool says milk dies after 39 units; the leaders sell 213 at *above* base
  price, because town demand drains the pool faster than that model assumes. We planted
  2 strawberry tiles where the meta plants 42.
- **"Movement is the bottleneck."** We spend 45% of actions walking and made it the top
  priority. The leaders spend 43.8% walking plus 15.7% idling — *less* efficient than us
  — and score three times more.

Copying the observed meta mix moved us from 6/20 to 19/20 against the dumper with no
routing change at all. `tools/analyze_replay.py` reproduces the analysis from any
downloaded episode.

## Quick start

```bash
python -m venv venv && . venv/bin/activate
pip install -U kaggle-environments pytest

python -m pytest tests/ -q                      # 23 tests, <1s
python tools/analyze.py                         # the economics, from first principles
python tools/arena.py farmbot starter --games 10
python tools/inspect_game.py --seed 7           # day-by-day dissection of one game
```

Current baseline over 20 seeded games with alternating seats:

| opponent | win rate | our mean | their mean |
|----------|---------:|---------:|-----------:|
| `starter` | 20/20 | $45,397 | $3,500 |
| `baselines/dumper.py` | **19/20** | **$64,992** | $50,642 |

Top of the leaderboard scores **$121–126k**, so we are at roughly half. See §8–9 of
`docs/STRATEGY.md` for the gap list, derived from dissecting the #1 agent's replay.

## Layout

```
main.py              submission entry point (see the loader warning below)
farmbot/
  agent.py           per-turn glue: plan -> jobs -> routing -> market orders
  planner.py         target farm composition, purchasing, hiring, land
  jobs.py            enumerates every job on the farm with a dollar value
  routing.py         assigns jobs to units, sticky claims, movement
  market.py          exact price model + selling policy
  constants.py       game constants mirrored from the engine
  config.py          tunables, overridable via FARMBOT_* env vars
tools/
  arena.py           head-to-head runner: win rate, CI, score stats
  analyze_replay.py  dissect a downloaded leaderboard replay (both players)
  build_submission.py  build + verify submission.tar.gz
  analyze.py         market depth, $/action ranking, tile allocation
  inspect_game.py    daily trace, sales breakdown, action budget
  sweep.py           parameter search over config.py
  scout.py           build/refresh opponent dossiers from replays
strategy/            what we have learned from real ladder games
  INDEX.md           archetype index (auto-generated)
  LOSSES.md          post-mortem per loss: cause, fix, how to beat them
  opponents/         one dossier per opponent archetype
tests/               contract tests + engine-parity tests
```

## Submitting

```bash
python tools/build_submission.py     # builds, checks the size limit, and plays a
                                     # real game from a clean extract before you ship
kaggle competitions submit kaggriculture -f submission.tar.gz -m "v1"
kaggle competitions submissions kaggriculture
```

Build via the script rather than a bare `tar`: it excludes `__pycache__`, asserts
`main.py` is at the archive root, and — most importantly — extracts the archive to a
scratch directory and plays a full game from there. That last step is the only thing
that catches the loader failure described below, which otherwise looks like a bad
strategy rather than a crash.

> **Two things about Kaggle's agent loader that will silently cost you a submission.**
> It `exec`s your file against an empty globals dict, so **`__file__` is not defined** —
> touching it raises `NameError`, the loader turns that into `InvalidArgument`, and your
> agent scores exactly its starting money. It also takes **the last callable in module
> globals**, not a function named `agent`. `main.py` handles both; if you restructure
> it, keep the entry point last and keep `__file__` guarded. We lost a full arena run to
> this before spotting it — the failure looks like a bad strategy, not a crash.

## Tuning

Every strategy constant is read from the environment, so you can search without editing
code:

```bash
FARMBOT_HERD_SLACK=8 python tools/arena.py farmbot starter --games 10
python tools/sweep.py --games 8 HERD_SLACK=3,6,10 JOB_ACTION_COST=1.9,2.8
```

Prefer settings with a high *minimum*, not just a high mean. The leaderboard plays many
games and one collapse costs more rating than one blowout wins.

One caveat: `baselines/dumper.py` deliberately reuses `farmbot.planner`, so a
`FARMBOT_*` override changes *both* sides of a sweep run against it. That is fine for
market/reserve knobs the dumper does not use, but for labour, land and herd settings it
makes the comparison meaningless — sweep those against `starter`, or against a frozen
copy of the agent.
