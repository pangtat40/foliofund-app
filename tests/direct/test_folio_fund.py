"""Direct (in-memory) tests for FolioFund.

Web fetches and LLM verdicts are mocked; consensus itself is exercised
by the Studionet integration evidence, not here.
"""
import time

import pytest

GEN = 10**18
CONTRACT = "contracts/folio_fund.py"
STANDARD = "Manifest must list items, dates, and a rights statement."


@pytest.fixture
def clock(monkeypatch):
    state = {"now": 1_800_000_000}
    monkeypatch.setattr(time, "time", lambda: state["now"])
    return state


def deploy(direct_vm, direct_deploy, sponsor):
    direct_vm.sender = sponsor
    direct_vm.value = 0
    return direct_deploy(CONTRACT)


def open_campaign(vm, fund, sponsor, value=6 * GEN, duration=3600):
    vm.sender = sponsor
    vm.value = value
    cid = fund.create_campaign(
        "Parish registers", "Registers 1900-1950", STANDARD,
        2 * GEN, GEN // 5, 3, duration, 60, 3600,
    )
    vm.value = 0
    return cid


def submit(vm, fund, archivist, cid=0, url="https://example.com/manifest"):
    vm.sender = archivist
    return fund.submit_batch(cid, url, "Batch summary", 10)


def mock_verdict(vm, verdict, appeal=False):
    vm.clear_mocks()
    vm.mock_web("example\\.(com|org)", {"status": 200, "body": "manifest page"})
    pattern = "appeal reviewer" if appeal else "reviewer of an archive"
    vm.mock_llm(pattern, '{"verdict": "%s", "reason": "mocked"}' % verdict)


def test_approve_challenge_uphold_pays(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie, clock
):
    fund = deploy(direct_vm, direct_deploy, direct_alice)
    cid = open_campaign(direct_vm, fund, direct_alice)
    bid = submit(direct_vm, fund, direct_bob, cid)
    assert fund.get_campaign(cid)["reserved_pool"] == str(2 * GEN)

    mock_verdict(direct_vm, "APPROVE")
    direct_vm.sender = direct_alice
    assert fund.review_batch(bid) == "APPROVE"
    assert fund.get_batch(bid)["status"] == "APPROVED"

    # Archivist cannot challenge their own batch.
    direct_vm.sender = direct_bob
    direct_vm.value = GEN // 5
    with direct_vm.expect_revert("archivist cannot challenge"):
        fund.challenge_batch(bid, "https://example.org/counter", "bad")
    # Exact bond is enforced.
    direct_vm.sender = direct_charlie
    direct_vm.value = GEN // 10
    with direct_vm.expect_revert("exact bond"):
        fund.challenge_batch(bid, "https://example.org/counter", "bad")

    direct_vm.value = GEN // 5
    fund.challenge_batch(bid, "https://example.org/counter", "not real")
    direct_vm.value = 0
    mock_verdict(direct_vm, "UPHOLD", appeal=True)
    assert fund.adjudicate_challenge(bid) == "UPHOLD"
    batch = fund.get_batch(bid)
    assert batch["status"] == "PAID"
    assert batch["payout"] == str(2 * GEN)
    assert fund.get_campaign(cid)["batches_paid"] == 1


def test_correct_then_resubmit_then_finalize(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    fund = deploy(direct_vm, direct_deploy, direct_alice)
    cid = open_campaign(direct_vm, fund, direct_alice)
    bid = submit(direct_vm, fund, direct_bob, cid)

    mock_verdict(direct_vm, "CORRECT")
    assert fund.review_batch(bid) == "CORRECT"
    assert fund.get_batch(bid)["status"] == "CORRECTION"

    # Only the archivist may resubmit, and only with a new URL.
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("only the archivist"):
        fund.resubmit_batch(bid, "https://example.org/fixed", "fixed")
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("new URL"):
        fund.resubmit_batch(bid, "https://example.com/manifest", "fixed")
    fund.resubmit_batch(bid, "https://example.org/fixed", "fixed")
    assert fund.get_batch(bid)["round"] == 2

    mock_verdict(direct_vm, "APPROVE")
    assert fund.review_batch(bid) == "APPROVE"
    with direct_vm.expect_revert("challenge window is still open"):
        fund.finalize_batch(bid)
    clock["now"] += 61
    fund.finalize_batch(bid)
    assert fund.get_batch(bid)["status"] == "PAID"


def test_reject_frees_reservation_and_duplicate_url_blocked(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    fund = deploy(direct_vm, direct_deploy, direct_alice)
    cid = open_campaign(direct_vm, fund, direct_alice)
    bid = submit(direct_vm, fund, direct_bob, cid)
    with direct_vm.expect_revert("already submitted"):
        submit(direct_vm, fund, direct_bob, cid)

    mock_verdict(direct_vm, "REJECT")
    assert fund.review_batch(bid) == "REJECT"
    campaign = fund.get_campaign(cid)
    assert campaign["reserved_pool"] == "0"
    assert campaign["available_pool"] == str(6 * GEN)
    assert fund.get_batch(bid)["status"] == "REJECTED"


def test_validation_and_close_refund(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    fund = deploy(direct_vm, direct_deploy, direct_alice)
    # Initial funding must cover at least one batch reward.
    direct_vm.sender = direct_alice
    direct_vm.value = GEN
    with direct_vm.expect_revert("initial funding"):
        fund.create_campaign(
            "T", "C", STANDARD, 2 * GEN, GEN // 5, 3, 3600, 60, 3600
        )
    direct_vm.value = 0

    cid = open_campaign(direct_vm, fund, direct_alice, value=6 * GEN)
    direct_vm.sender = direct_bob
    direct_vm.value = 2 * GEN
    fund.contribute(cid)
    direct_vm.value = 0

    # Only sponsor closes early; refunds are pro-rata (6:2 of 8 GEN).
    with direct_vm.expect_revert("only the sponsor"):
        fund.close_campaign(cid)
    direct_vm.sender = direct_alice
    assert fund.close_campaign(cid) == "CLOSED"
    assert fund.claim_refund(cid) == str(6 * GEN)
    direct_vm.sender = direct_bob
    assert fund.claim_refund(cid) == str(2 * GEN)
    with direct_vm.expect_revert("nothing to refund"):
        fund.claim_refund(cid)


def test_dead_counter_evidence_settles_inconclusive(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie, clock
):
    """Reviewer case: counter-evidence URL fails render and GET.

    Adjudication must return a complete INCONCLUSIVE result (same
    validator check) instead of raising: archivist paid, bond
    refunded, batch settled, campaign refunds can open.
    """
    fund = deploy(direct_vm, direct_deploy, direct_alice)
    cid = open_campaign(direct_vm, fund, direct_alice)
    bid = submit(direct_vm, fund, direct_bob, cid)
    mock_verdict(direct_vm, "APPROVE")
    assert fund.review_batch(bid) == "APPROVE"

    direct_vm.sender = direct_charlie
    direct_vm.value = GEN // 5
    fund.challenge_batch(bid, "https://dead.invalid/counter", "gone")
    direct_vm.value = 0
    assert fund.get_campaign(cid)["bonds_held"] == str(GEN // 5)

    # Manifest still fetchable; counter-evidence unmocked = dead.
    direct_vm.clear_mocks()
    direct_vm.mock_web("example\\.com", {"status": 200, "body": "manifest"})
    assert fund.adjudicate_challenge(bid) == "INCONCLUSIVE"
    batch = fund.get_batch(bid)
    assert batch["status"] == "PAID"
    assert batch["challenge_verdict"] == "INCONCLUSIVE"
    assert "counter-evidence fetch failed" in batch["verdict_reason"]
    campaign = fund.get_campaign(cid)
    assert campaign["bonds_held"] == "0"
    assert campaign["pending_batches"] == 0

    # Refunds can now open: close + claim the unused pool.
    direct_vm.sender = direct_alice
    assert fund.close_campaign(cid) == "CLOSED"
    assert fund.claim_refund(cid) == str(4 * GEN)


def test_dead_manifest_review_returns_correct(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    """Symmetric case: manifest URL dead at review -> CORRECT, and a
    second dead round settles REJECT freeing the reservation."""
    fund = deploy(direct_vm, direct_deploy, direct_alice)
    cid = open_campaign(direct_vm, fund, direct_alice)
    bid = submit(direct_vm, fund, direct_bob, cid,
                 url="https://dead.invalid/manifest")
    direct_vm.clear_mocks()  # nothing fetchable
    assert fund.review_batch(bid) == "CORRECT"
    assert fund.get_batch(bid)["status"] == "CORRECTION"

    direct_vm.sender = direct_bob
    fund.resubmit_batch(bid, "https://dead.invalid/manifest-2", "retry")
    assert fund.review_batch(bid) == "CORRECT"
    assert fund.get_batch(bid)["status"] == "REJECTED"
    campaign = fund.get_campaign(cid)
    assert campaign["reserved_pool"] == "0"
    assert campaign["available_pool"] == str(6 * GEN)
