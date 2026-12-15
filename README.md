# FolioFund — community archive digitization fund (dApp)

**Live app:** https://pangtat40.github.io/foliofund-app/
**Contract (GenLayer Studionet, chain 61999):**
[`0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3`](https://explorer-studio.genlayer.com/address/0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3)

FolioFund funds the digitization of community archives — parish
registers, local newspaper back-catalogues, oral-history collections —
batch by batch. A sponsor opens a campaign naming the collection, the
manifest/metadata standard (prose), a fixed reward per accepted batch,
a challenge bond, and deadlines, and seeds a GEN pool anyone can top
up. Archivists submit digitization batch manifest URLs; the reward is
reserved at submission. GenLayer validators independently fetch the
manifest and an LLM judges it against the standard under consensus
(Optimistic Democracy), returning one closed verdict: `APPROVE`,
`CORRECT` (one correction round), `REJECT`, or `DUPLICATE`. Approvals
face a bonded challenge window with counter-evidence re-judgment
(`UPHOLD` / `OVERTURN` / `INCONCLUSIVE`). Unused pool refunds
contributors pro-rata. There is no admin, owner-withdraw, or pause
path — money moves only through the state machine.

**Evidence-fetch failure never locks funds** (reviewer fix,
2026-12-15): if a page persistently fails both render and GET, judging
returns a complete result under the same validator check instead of
raising. In adjudication that is `INCONCLUSIVE`: the approval stands,
the archivist is paid the reserved reward, and the challenger bond is
refunded — an unreachable counter-evidence URL proves nothing either
way, so neither side is punished (forfeiting the bond would punish a
challenger for a hosting/DNS failure; overturning would punish the
archivist for evidence nobody could read). The batch settles, pending
count drops, and campaign refunds can open. Symmetrically, a manifest
that cannot be fetched at review returns `CORRECT` (one correction
round with a reachable URL; `REJECT` on round 2), freeing the
reservation instead of stranding it in `SUBMITTED`. Live proof:
`tests/integration/demo_reviewer_fix.mjs` against the contract above —
dead counter-evidence (`*.invalid`) → `INCONCLUSIVE` → PAID, bond
refunded, close + refund claimed, contract balance 0, then a normal
approve → finalize path.

## Why GenLayer

Whether a digitization batch is complete and correctly catalogued is a
judgment over web content. Deterministic code cannot read the manifest
page or weigh it against a prose standard. FolioFund puts fetch +
judgment inside AI-validator consensus
(`gl.vm.run_nondet_unsafe`, custom leader/validator functions, closed
verdict sets, all party/page text fenced as untrusted), so payment for
archival work is decided by the network, not the sponsor who funded it.

## Try it (exact visitor path)

1. Open https://pangtat40.github.io/foliofund-app/ — campaigns and
   batches load read-only, no wallet needed.
2. Click **Create demo wallet**, then **Fund from Studionet faucet**
   (throwaway in-browser account, simulation funds only).
3. In **Open a campaign**, keep the prefilled example and click
   **Create + fund campaign**. Watch submitted → pending → finalized.
4. On your new campaign card click **Submit batch**, manifest
   `https://example.com/`, any summary, item count 10.
5. Click **⚖ Review** on the batch. Validators fetch the page and the
   LLM verdict (expected `APPROVE`) appears on the batch card.
6. Either **Challenge** it with counter-evidence + bond and
   **Adjudicate**, or wait out the challenge window and
   **Finalize & pay**. Close the campaign and **Claim refund** to see
   pro-rata refunds.

## Project structure

```
contracts/folio_fund.py     Intelligent Contract (pinned GenVM Depends)
tests/direct/               in-memory tests, mocked web/LLM verdicts
tests/integration/          live Studionet end-to-end (real consensus)
frontend/                   static dApp source (genlayer-js)
  src/config.js             typed deployment config (address/chain/schema)
  src/app.js                reads vs writes, tx state UX, demo wallet
docs/                       built site served by GitHub Pages
assets/                     logo + demo video
gltest.config.yaml          test network configuration
```

## Quality gates

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/genvm-lint check contracts/folio_fund.py --json   # lint+validate
.venv/bin/python -m pytest tests/direct/ -v                 # direct tests
npm install && npm run test:integration                     # live Studionet
npm run build                                               # frontend -> docs/
```

- **Lint:** `genvm-lint check` passes (18 methods: 12 write, 6 view);
  warnings only for `time.time()` deadline reads and a newer runner
  being available (the deployed contract keeps its proven pinned
  runner `py-genlayer:1jb45aa8…`).
- **Direct tests:** written for approve/challenge/uphold,
  correct/resubmit/finalize, reject, access control, refunds, and
  evidence-fetch failure (dead counter-evidence → `INCONCLUSIVE`
  settlement; dead manifest → `CORRECT`) with mocked web/LLM. In the
  build environment, genlayer-test's direct loader still fails to
  import the contract (`unexpected end of memory`, re-verified
  2026-12-15) — an environment/tooling blocker. Next step on a
  healthy machine: `pytest tests/direct/ -v`. The fetch-failure paths
  are proven live on Studionet instead (see above).
- **Integration:** `tests/integration/test_studionet.mjs` deploys fresh
  to Studionet and runs create → submit → review with real consensus.
  The production contract above was additionally demoed end to end on
  2026-12-14: 3 batches APPROVE/PAID (one via UPHOLD challenge),
  CORRECT→resubmit→APPROVE→PAID, REJECT→refund, pro-rata and expiry
  refunds, final contract balance 0 (see foliofund-genlayer repo).

## Frontend notes

Reads (`readContract`) need no wallet. Writes use a clearly-labelled
in-browser demo wallet (`createAccount`) funded via Studionet's
`sim_fundAccount` simulation faucet; fees are estimated separately
from contract value (`estimateTransactionFeesForWrite`), and every
write shows submitted → pending → finalized/failed. The deployed
schema was inspected (`genvm-lint schema` + live reads) before wiring
the UI; addresses/chain live in `frontend/src/config.js`.

## License

MIT
