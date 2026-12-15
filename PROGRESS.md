# FolioFund dApp — PROGRESS

Updated 2026-12-14 (Builder Project package finished after user "Lanjut").

## Deliverable
- Live app: https://pangtat40.github.io/foliofund-app/ (GitHub Pages,
  legacy build from `main:/docs`, status built; verified 2026-12-14:
  HTTP 200, page renders, config points at production contract).
- Repo: https://github.com/pangtat40/foliofund-app
- Production contract (Studionet, chain 61999):
  0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3
  Explorer: https://explorer-studio.genlayer.com/address/0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3
  Live reads verified 2026-12-14 via genlayer-js readContract:
  campaign_count=2, batch_count=3, contract_balance=0 (matches demo).

## Quality gates (genlayer-dev workflow)
- Lint: `genvm-lint check contracts/folio_fund.py --json` PASS
  (18 methods: 12 write, 6 view; warnings only for time.time()
  deadline reads + newer runner available; deployed contract keeps
  pinned runner py-genlayer:1jb45aa8…).
- Direct tests: written (tests/direct/test_folio_fund.py — approve/
  challenge/uphold, correct/resubmit/finalize, reject, access
  control, refunds, mocked web/LLM) but BLOCKED in build environment:
  genlayer-test 0.30.2 direct loader failed to import the contract
  ("unexpected end of memory", GenVM bundles rc19/rc16), reproduced
  outside pytest as a hang. Honest blocker; next step on a healthy
  machine: `pytest tests/direct/ -v`.
- Integration: PASSED live on Studionet — fresh deploy
  0x8Fe00482436455870697e4678dD664F253797CEA, create → submit →
  review with real consensus, verdict APPROVE.
- Production demo (2026-12-14, builder2): 3 batches APPROVE/PAID
  (one via UPHOLD challenge), CORRECT→resubmit→APPROVE→PAID,
  REJECT→refund, pro-rata + expiry refunds, final balance 0.

## Assets
- assets/logo.png — 512×512 PNG, 62 KB, code-drawn.
- assets/foliofund-demo.mp4 — 59.2 s, 1080×1920, English VO +
  subtitles (gitignored via *.mp4; uploaded to Muse storage for
  the user to post on X).
- SUBMISSION.md — paste-ready Portal Project form values.

## State
Portal NOT submitted — user fills the form himself (steps in
SUBMISSION.md). Deployed from throwaway Studionet accounts; Portal-
linked wallet key never imported. Studionet simulation funds only.
