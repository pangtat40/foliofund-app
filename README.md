# FolioFund — community archive digitization fund (dApp)

**Live app:** https://pangtat40.github.io/foliofund-app/
**Contract (GenLayer Studionet, chain 61999):**
[`0xeEB23dA937fFd64f887492771644a9B84A327E7C`](https://explorer-studio.genlayer.com/address/0xeEB23dA937fFd64f887492771644a9B84A327E7C)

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
  correct/resubmit/finalize, reject, access control, and refunds with
  mocked web/LLM. In the build environment, genlayer-test 0.30.2's
  direct loader failed to import the contract
  (`unexpected end of memory`, GenVM bundles rc19 and rc16) — an
  environment/tooling blocker, reproduced outside pytest as a hang.
  Next step on a healthy machine: `pytest tests/direct/ -v`.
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
