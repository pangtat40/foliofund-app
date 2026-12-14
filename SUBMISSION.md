# FolioFund — Portal Builder Project submission (paste-ready)

Prepared 2026-12-14. Live app: https://pangtat40.github.io/foliofund-app/
Repo: https://github.com/pangtat40/foliofund-app
Contract (Studionet): https://explorer-studio.genlayer.com/address/0xeEB23dA937fFd64f887492771644a9B84A327E7C

## 01 Identity

**Logo:** upload `assets/logo.png` (512×512 PNG, 62 KB — within
128–2048 px / max 2 MB). Download link sent to the user separately.

**Project Name:**
FolioFund

**Primary Tag:** Dispute Resolution
Reasoning: FolioFund's core mechanic is adjudication — every batch is
judged by AI validators under consensus, approvals face a bonded
challenge window, and counter-evidence triggers re-judgment
(UPHOLD / OVERTURN / INCONCLUSIVE). That is dispute resolution over
subjective web evidence, which is exactly GenLayer's adjudication
layer. (Runner-up if the steward prefers: AI & Agents.)

**Tag 1 / Tag 2 guidance:** the subtag options only appear after the
primary tag is picked, so choose the two closest precise topics
offered under Dispute Resolution — prefer anything like
"Adjudication", "AI Judges / LLM Judging", "Escrow", "Grants &
Funding", or "Challenges / Appeals" if present. If none of those
exist, pick the two nearest to adjudication/escrow rather than
generic topics.

## 02 Project Summary — One-liner (≤180 chars)

A community archive digitization fund where GenLayer validators fetch each scan-batch manifest and an LLM judges it on-chain before payment.

## 03 Project Overview — Description (≤1,000 chars)

FolioFund funds the digitization of community archives — parish registers, newspaper back-catalogues, oral-history collections — batch by batch. A sponsor opens a campaign naming the collection, the manifest standard in plain language, a fixed reward per accepted batch, a challenge bond, and deadlines, and seeds a GEN pool anyone can top up. Archivists submit batch manifest URLs; the reward is reserved at submission. GenLayer validators independently fetch the manifest and an LLM judges it against the standard under consensus: APPROVE, CORRECT (one correction round), REJECT, or DUPLICATE. Approvals face a bonded challenge window with counter-evidence re-judgment; unused pool refunds contributors pro-rata. No admin backdoor — payment is decided by the network, not the sponsor. Live dApp with demo wallet; contract demoed end to end on Studionet.

## 04 Demo Video (optional)

Post `assets/foliofund-demo.mp4` (59 s, vertical, English voiceover +
subtitles; download link sent separately) on X, then paste the direct
post link into the Demo URL field. Suggested post text:

> 📚 Introducing FolioFund — a community archive digitization fund built as an Intelligent Contract on @GenLayer.
>
> Sponsors fund campaigns, archivists submit scan-batch manifests, and validators + an LLM judge each batch on-chain: APPROVE, CORRECT, REJECT, or DUPLICATE. Bonded challenges, automatic payouts, pro-rata refunds.
>
> Try the live app 👉 https://pangtat40.github.io/foliofund-app/
>
> Preserving history, one verified batch at a time. #GenLayer #IntelligentContracts

## 05 How-to — Write the exact path

Step 1 — Heading: Open the live app
Instruction: Go to https://pangtat40.github.io/foliofund-app/ . Campaigns and batches load read-only from the Studionet contract — no wallet needed to browse.

Step 2 — Heading: Create and fund a demo wallet
Instruction: Click "Create demo wallet", then "Fund from Studionet faucet". This makes a throwaway in-browser account with simulation funds only; nothing real is at stake.

Step 3 — Heading: Open a campaign
Instruction: In "Open a campaign", keep the prefilled example (collection, manifest standard, reward, bond, deadlines) or edit it, then click "Create + fund campaign" and watch the transaction go submitted → pending → finalized. Your campaign card appears in the list.

Step 4 — Heading: Submit a digitization batch
Instruction: On your campaign card click "Submit batch", enter manifest URL https://example.com/ , any short summary, item count 10, and submit. The batch reward is reserved from the pool.

Step 5 — Heading: Trigger the on-chain review
Instruction: Click "⚖ Review" on the batch. GenLayer validators fetch the manifest page and an LLM judges it against the campaign standard under consensus; the verdict (expected APPROVE for the example) appears on the batch card.

Step 6 — Heading: Challenge or finalize
Instruction: Either click "Challenge", add counter-evidence and the bond, then "Adjudicate" for re-judgment (UPHOLD / OVERTURN / INCONCLUSIVE), or wait out the challenge window and click "Finalize & pay" to release the reward to the archivist.

Step 7 — Heading: Close and refund
Instruction: Close the campaign from its card, finalize the close, then "Claim refund" to withdraw your pro-rata share of the unused pool.

## 06 Review Verification — Prove the path works

**Expected verification outcome (≤500 chars):**
Following the how-to on the live app: a new campaign card appears after funding; submitting the example manifest creates a batch with the reward reserved; clicking Review returns an LLM verdict under validator consensus (APPROVE for https://example.com/); Finalize & pay releases the reward, and closing the campaign lets the sponsor claim a pro-rata refund. All state is read live from the Studionet contract linked below.

**Contract Link 1:**
https://explorer-studio.genlayer.com/address/0xeEB23dA937fFd64f887492771644a9B84A327E7C

## Phone steps for the user

1. Download logo.png and foliofund-demo.mp4 from the links sent in chat.
2. Post the video on X with the suggested text; copy the post link.
3. Open portal.genlayer.foundation/submit-contribution → Builder → Project.
4. 01: upload logo, name "FolioFund", Primary Tag "Dispute Resolution",
   pick the two closest subtags per the guidance above.
5. 02: paste the one-liner. 03: paste the description.
6. 04: paste the X post link. 05: add the 7 how-to steps.
7. 06: paste the expected outcome and the contract link.
8. Submit, screenshot the confirmation.
