# Adaptive counter — sources and attribution

## Base trajectory

- Source: user-supplied public Kaggriculture replay, episode **90635995**.
- Donor: winning seat 0, team **Seb (allegedly)**.
- Extraction: recorded actions 1–719, stored as a compressed JSON action list.
- Canonical action SHA-256:
  `2e561e610d5d2771396b0e6f10100d8f7b948a33592b4a82ece102fb6c3089d4`.

The replay trajectory is not claimed as original work. Raw replay JSON is not
committed because it is about 30 MB; the test suite reconstructs the provenance
against the user's local replay when available.

## Inherited mechanisms

`kaggriculture_adaptive_route.py` retains two mechanisms from the public v22
artifact audited in the packaged `UPSTREAM_ATTRIBUTION.md` and, in the
repository, under `agents/hybrid/ATTRIBUTION.md`:

- actor-local weed transaction repair;
- in-place SELL-slot ranking using the official price-impact curve.

The upstream lineage and public notebook references for those mechanisms are
preserved in `agents/hybrid/ATTRIBUTION.md`, including Kaito v21.1 Conditional
Memory and Rayk Kretzschmar's price-impact work.

## New work in this repository

- transcription and exact-hash verification of episode 90635995's winning
  action trace;
- evaluation against both supplied Wufang traces and public v22;
- endgame liquidation using only unused market-order slots;
- comparison report in `strategy/WUFANG_COMPARATIVE.md`;
- tests that prohibit runtime identity fields and verify the route differs from
  public v22.

Before redistributing or submitting a public notebook, verify the competition's
current licensing and attribution requirements. Attribution does not itself
establish that every public artifact is legally reusable.
