# FolioFund — reply to reviewer request (zoefunds, Dec 15 2026)

Paste-ready English text for the Portal "More information requested"
response:

---

Thank you — fixed exactly as requested, redeployed, and demoed live on
Studionet.

**What changed** (contracts/folio_fund.py, both repos updated):
`_fetch()` no longer raises when a page persistently fails both render
and GET (or yields no readable text); it returns None, and the judge
returns a complete result in the same shape
({verdict, reason, evidence_hash}) under the unchanged validator check
(validators re-run the judge and must agree on the verdict). In
`adjudicate_challenge`, a dead counter-evidence URL — or a dead
manifest URL — now settles as INCONCLUSIVE instead of leaving the
batch in CHALLENGED forever. Disposition follows the existing
INCONCLUSIVE semantics: the approval stands, the archivist is paid the
reserved reward, and the challenger bond is refunded (an unreachable
URL proves nothing either way, so neither side is punished; forfeiting
the bond would punish a challenger for a hosting/DNS failure, and
overturning would punish the archivist for evidence nobody could
read). The batch leaves the pending set, so campaign close and
pro-rata refunds open normally. Symmetric case fixed too: a manifest
that cannot be fetched at review returns CORRECT (one correction round
with a reachable URL; REJECT on round 2, reservation freed) instead of
stranding the reserved reward in SUBMITTED.

**New contract (Studionet):**
0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3
https://explorer-studio.genlayer.com/address/0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3
Live app updated to point at it: https://pangtat40.github.io/foliofund-app/
Repos: https://github.com/pangtat40/foliofund-app and
https://github.com/pangtat40/foliofund-genlayer

**Demo evidence** (tests/integration/demo_reviewer_fix.mjs, fresh
throwaway accounts; campaign reward 1 GEN, bond 0.2 GEN, funded 3 GEN):
- deploy: 0xd692dac4fdde038161d1d83354b99aae6f3a6a87a55790650729e947c2783708
- review APPROVE: 0x361c753e45ed182f48e7aba29277fabd725cb26c505950912f93540ac9ebbcbd
- bonded challenge, counter-evidence
  https://foliofund-dead-evidence.invalid/counter (unresolvable):
  0x226bb066750ef08cff7742b5c5b304823444d22d7acb9c84b93066fb28d53b4a
- adjudicate → INCONCLUSIVE, batch PAID:
  0x50668ecd44726b2ccdecba67ebefea7bac5e4eac02717589fd40f0381040b7cb
  (reason on-chain: "counter-evidence fetch failed (render and GET)";
  archivist balance +1 GEN, challenger bond refunded,
  bonds_held/reserved/pending all 0)
- close + claim refund (2 GEN unused pool):
  0x18dc738f7ba3442365847eab33dc2dffffa1df7d5c0427b610185442e87d67e5 /
  0x324ac3d2404347fd79dffc1cf1505154beff424b59de24797973fca9d51bfeee
  (contract balance back to 0)
- normal path re-demoed on the same contract (approve → challenge
  window → finalize → PAID 1 GEN):
  0x4f142390aeef7eecc82627258e677f39fc61d028b1388c93c87c677dff4a37d2 /
  0xab60453129135a88663ecf9e33d9798a595d2088b018832c99081675f009e596

Lint passes (genvm-lint check, 18 methods). Direct tests for both
fetch-failure paths were added (tests/direct/test_folio_fund.py);
genlayer-test's direct loader still fails to import the contract in
our environment ("unexpected end of memory", noted in the README), so
the paths are proven by the live Studionet demo above.
