# Wufang win/loss comparative study

## Scope and verdict

This audit uses every recorded turn in the two files supplied under
`leaderboard/`:

| episode | matchup | result |
|---|---|---:|
| 90689237 | venks vs Wufang Hong | Wufang **$116,853** to $113,042 |
| 90635995 | Seb (allegedly) vs Wufang Hong | Wufang lost **$99,778** to $112,160 |

The two Wufang games are **not the same agent**. In episode 90635995, 713 of
719 field decisions match the public v22 production route; most differences
are market orders. In episode 90689237, only 12 of 719 field decisions match
v22. Wufang was therefore testing or serving at least two policy versions.

The stable idea across both versions is the familiar 75-tile premium basin:
12 melons, 42 strawberries, 8 cows, 6 sheep, land on days 7 and 11. The route,
labor schedule, feed trading, and sell controller changed around that basin.

## What changed between Wufang's win and loss

| measurement | win, episode 90689237 | loss, episode 90635995 |
|---|---:|---:|
| final coins | **$116,853** | **$99,778** |
| unit actions | 6,567 | 6,901 |
| movement | 43.8% | 47.2% |
| PASS | 15.7% | 11.8% |
| hires | 259, peak 14/day | 277, peak 14/day |
| land purchase days | 7, 11 | 7, 11 |
| bought wheat | 267 | **985** |
| sold wheat | 273 | **825** |
| strawberry sold | 292 | 313 |
| melon sold | 144 | 144 |
| milk sold | 213 | 237 |
| wool sold | 149 | 164 |

The losing version performs much more wheat cycling. It requests 985 wheat
purchases and 825 wheat sales while servicing the same 14-animal target. That
raises action-independent trading volume but pays the buy/sell spread and ties
cash to feed inventory. It also walks more.

## Why the winning game won

The opponent used almost the same 75-tile premium economy. Wufang did not win
by producing more: it sold one fewer strawberry, the same 144 melons, the same
213 milk, three fewer wool, and the same fertilizer volume within replay-count
rounding. It won the contested price queue.

Approximate value at the recorded quotes shows the edge:

- strawberry: Wufang +$1.9k;
- melon: Wufang +$2.5k;
- wool: Wufang +$2.1k;
- milk: Wufang -$0.4k.

This is a market-order timing victory inside a converged production basin, not
proof that the basin is unbeatable.

## Why the losing game lost

The winner used a different basin:

| Seb's winning counter | measured value |
|---|---:|
| land days | **5, 8, 10** — all 100 tiles |
| mature target | 42 strawberry, 18 melon, 9 cow, 10 sheep |
| unit actions | **7,722** |
| hires | 308, peak 12/day |
| strawberry sold | 309 |
| melon sold | 126 |
| milk sold | 224 |
| wool sold | **205** |

Seb's counter enters all land earlier and carries five more animals. It wins
the wool and strawberry queues before Wufang's v22-like market controller. The
recorded quote-value gap is about +$11.4k in strawberry and +$9.6k in wool for
Seb. Wufang's +$34.5k wheat-sales advantage is largely offset by buying 624 more
wheat units and servicing the resulting market spread.

## The new counter

`agents/adaptive_counter/` uses the winning 100-tile trace as an execution
teacher, not Wufang's public v22 route. More than 600 of its 719 base decisions
differ from v22. The runtime adds:

1. actor-local weed repair instead of blindly continuing after a random weed;
2. official nonlinear price-impact ranking within existing SELL slots;
3. hand-count alignment when stochastic state changes the available labor;
4. terminal liquidation in unused market slots;
5. no opponent names, episode ids, team ids, or private opponent state.

This is deliberately not described as a learned or fully closed-loop agent. It
is a replay-derived counter route with state-based safety layers. That boundary
matters for both scientific honesty and attribution.

## Evaluation

| candidate matchup | games | result | mean margin |
|---|---:|---:|---:|
| adaptive counter vs current v22-derived hybrid | 100 fresh seeds, alternating seats | **92W–8L** | **+$7,623** |
| adaptive counter vs Wufang win trace | 4 fresh seeds | **4W–0L** | **+$5,813** |
| adaptive counter vs Wufang loss trace | 4 fresh seeds | **4W–0L** | **+$8,146** |
| adaptive counter vs Seb win trace | 4 fresh seeds | **4W–0L** | **+$4,658** |

On the original recorded seeds, replayed counterfactually:

| opponent | counter | recorded route |
|---|---:|---:|
| Wufang win trace | **$90,976** | $75,844 |
| Wufang loss trace | **$113,164** | $98,785 |
| Seb win trace | **$80,710** | $76,581 |

### Reproduction record

- Engine: `kaggle-environments` 1.32.5, 720 steps.
- Main gate: seeds 2000–2099, swapping seats every game, run with:
  `python tools/arena.py agents/adaptive_counter/main.py agents/hybrid/main.py --games 100 --jobs 12 --seed0 2000 --quiet`.
- Candidate code SHA-256: `main.py`
  `37fc505d898f4111683ac7af6d420cd9720f70cd2d451c97db7f1e6aa2f15b72`;
  route module
  `5856353c244fcb55454e9fa265b94c6498460e7c2c2725da73391f499c816e42`.
- Hybrid opponent SHA-256: `main.py`
  `1b1c1793cfc33feeaaa260ce3e45cb2225000c61f51542a2c40064b738104ac4`;
  route module
  `ad6954c1e8e1cebbbc4dbce59686214ec0627d70e70dd495e00585f528e67168`.
- The three fixed-route forensic matchups used seeds 1300–1303 with
  alternating seats. Canonical action hashes are Wufang-win
  `9d59c1edb498ef988f00187c3a322d26a47490a071413dfeb92d49101ed512f1`,
  Wufang-loss
  `d704bf6dcbf3c34c790c6898a87978623e1861e772e9b616d0d97106c301d51b`,
  and Seb-win
  `2e561e610d5d2771396b0e6f10100d8f7b948a33592b4a82ece102fb6c3089d4`.
- A canonical action hash is SHA-256 of compact JSON (`separators=(",", ":")`)
  for steps 1–719 in seat order. The two supplied raw replay files are required
  to regenerate the fixed-route artifacts; they are intentionally not
  committed because they are roughly 30 MB each.

## Limitations and next gate

- Recorded routes do not adapt to our counterfactual actions. These results are
  strong sparring evidence, not an official-ladder guarantee.
- The 100-game hybrid result has a 92% win rate with a 95% Wilson interval of
  approximately 85–96%. This clears the local replacement gate, but a live
  ladder slot is still needed because local policies cannot represent every
  opponent.
- The route is derived from a public replay and must retain attribution. Confirm
  competition redistribution and notebook-license requirements before public
  release.
- A genuinely original closed-loop spatial executor remains the long-term
  project. The first egg-based attempt was rejected after scoring only ~$34k;
  its 58% movement and under-serviced CARE loop showed that changing the target
  economy without solving routing is not enough.
