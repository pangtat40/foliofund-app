import { createAccount, createClient, isSuccessful } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
import { CONFIG } from "./config.js";

const GEN = 10n ** 18n;
const $ = (id) => document.getElementById(id);
const readClient = createClient({ chain: studionet });
let wallet = null; // { account, client }
let campaigns = [];
let batches = [];

const fmtGen = (wei) => {
  const v = BigInt(wei ?? 0);
  const whole = v / GEN;
  const frac = ((v % GEN) * 10000n) / GEN;
  return frac === 0n ? `${whole}` : `${whole}.${String(frac).padStart(4, "0").replace(/0+$/, "")}`;
};
const parseGen = (s) => {
  const [w, f = ""] = String(s).trim().split(".");
  return BigInt(w || "0") * GEN + BigInt((f + "000000000000000000").slice(0, 18) || "0");
};
const short = (a) => (a ? `${a.slice(0, 6)}…${a.slice(-4)}` : "—");
const when = (ts) => (Number(ts) ? new Date(Number(ts) * 1000).toLocaleString() : "—");
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));

function logTx(label, state, detail = "") {
  const el = document.createElement("div");
  el.className = `tx tx-${state}`;
  el.innerHTML = `<strong>${esc(label)}</strong> <span class="badge">${esc(state)}</span> ${esc(detail)}`;
  $("txlog").prepend(el);
  return el;
}

// --- demo wallet ------------------------------------------------------------
function loadWallet() {
  const pk = localStorage.getItem("foliofund-demo-pk");
  if (pk) setWallet(pk);
}
function setWallet(pk) {
  const account = createAccount(pk);
  wallet = { account, client: createClient({ chain: studionet, account }) };
  $("wallet-status").innerHTML =
    `Demo wallet <code>${account.address}</code> — throwaway, Studionet only. ` +
    `Never send real funds to it.`;
  refreshBalance();
}
async function refreshBalance() {
  if (!wallet) return;
  try {
    const bal = await readClient.getBalance({ address: wallet.account.address });
    $("wallet-balance").textContent = `${fmtGen(bal)} GEN`;
  } catch { $("wallet-balance").textContent = "?"; }
}
$("btn-wallet").onclick = () => {
  let pk = localStorage.getItem("foliofund-demo-pk");
  if (!pk) {
    const bytes = crypto.getRandomValues(new Uint8Array(32));
    pk = "0x" + [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
    localStorage.setItem("foliofund-demo-pk", pk);
  }
  setWallet(pk);
  logTx("Demo wallet ready", "finalized", wallet.account.address);
};
$("btn-fund").onclick = async () => {
  if (!wallet) return alert("Create the demo wallet first.");
  const el = logTx("Fund demo wallet (Studionet simulation faucet)", "submitted");
  try {
    const res = await fetch(CONFIG.rpcUrl, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "sim_fundAccount",
        params: [wallet.account.address, Number(20n * GEN)] }),
    });
    const body = await res.json();
    if (body.error) throw new Error(JSON.stringify(body.error));
    el.className = "tx tx-finalized";
    el.querySelector(".badge").textContent = "finalized";
    await refreshBalance();
  } catch (e) {
    el.className = "tx tx-failed";
    el.querySelector(".badge").textContent = "failed";
    el.append(` ${e.message}`);
  }
};

// --- reads (view calls, no wallet needed) -----------------------------------
async function read(fn, args = []) {
  return readClient.readContract({ address: CONFIG.contractAddress, functionName: fn, args });
}
async function refresh() {
  $("status").textContent = "Reading contract…";
  try {
    const [nc, nb] = await Promise.all([read("campaign_count"), read("batch_count")]);
    campaigns = await Promise.all(
      Array.from({ length: Number(nc) }, (_, i) => read("get_campaign", [i])));
    batches = await Promise.all(
      Array.from({ length: Number(nb) }, (_, i) => read("get_batch", [i])));
    $("status").textContent =
      `${nc} campaigns · ${nb} batches · contract ${short(CONFIG.contractAddress)} on ${CONFIG.chainName}`;
    render();
  } catch (e) {
    $("status").textContent = `Read failed: ${e.message}`;
  }
  refreshBalance();
}

function batchActions(b, id) {
  const c = campaigns[Number(b.campaign_id)];
  const now = Math.floor(Date.now() / 1000);
  const btns = [];
  if (b.status === "SUBMITTED")
    btns.push(`<button data-act="review_batch" data-id="${id}">⚖ Review (validators + LLM)</button>`);
  if (b.status === "APPROVED" && now > Number(b.challenge_deadline))
    btns.push(`<button data-act="finalize_batch" data-id="${id}">Finalize & pay</button>`);
  if (b.status === "APPROVED" && now <= Number(b.challenge_deadline))
    btns.push(`<button data-act="challenge" data-id="${id}">Challenge (bond ${fmtGen(c.challenge_bond)} GEN)</button>`);
  if (b.status === "CHALLENGED")
    btns.push(`<button data-act="adjudicate_challenge" data-id="${id}">⚖ Adjudicate challenge</button>`);
  if (b.status === "CORRECTION")
    btns.push(`<button data-act="resubmit" data-id="${id}">Resubmit corrected manifest</button>`);
  if (b.status === "CORRECTION" && now > Number(b.correction_deadline))
    btns.push(`<button data-act="expire_batch" data-id="${id}">Expire correction</button>`);
  return btns.join(" ");
}

function render() {
  $("campaigns").innerHTML = campaigns.map((c, i) => `
    <article class="card">
      <h3>#${i} ${esc(c.title)} <span class="badge">${esc(c.status)}</span></h3>
      <p>${esc(c.collection)}</p>
      <p class="muted"><strong>Standard:</strong> ${esc(c.standard)}</p>
      <ul class="stats">
        <li>Pool available <strong>${fmtGen(c.available_pool)} GEN</strong></li>
        <li>Reserved <strong>${fmtGen(c.reserved_pool)} GEN</strong></li>
        <li>Reward/batch <strong>${fmtGen(c.batch_reward)} GEN</strong></li>
        <li>Batches paid <strong>${c.batches_paid}/${c.max_batches}</strong></li>
        <li>Pending <strong>${c.pending_batches}</strong></li>
        <li>Deadline <strong>${when(c.deadline)}</strong></li>
        <li>Sponsor <code>${short(c.sponsor)}</code></li>
      </ul>
      <div class="row">
        <button data-act="contribute" data-id="${i}">Top up pool</button>
        <button data-act="submit" data-id="${i}">Submit batch</button>
        <button data-act="close_campaign" data-id="${i}">Close (sponsor)</button>
        <button data-act="finalize_close" data-id="${i}">Finalize close</button>
        <button data-act="claim_refund" data-id="${i}">Claim refund</button>
      </div>
      <div class="batches">
        ${batches.map((b, bid) => Number(b.campaign_id) !== i ? "" : `
          <div class="batch">
            <strong>Batch #${bid}</strong> <span class="badge">${esc(b.status)}</span>
            round ${b.round} · ${b.item_count} items · archivist <code>${short(b.archivist)}</code><br>
            <a href="${esc(b.manifest_url)}" target="_blank" rel="noopener">${esc(b.manifest_url)}</a>
            <div>${esc(b.summary)}</div>
            ${b.verdict ? `<div>Verdict <strong>${esc(b.verdict)}</strong> — ${esc(b.verdict_reason)}</div>` : ""}
            ${b.challenge_verdict ? `<div>Challenge <strong>${esc(b.challenge_verdict)}</strong> by <code>${short(b.challenger)}</code></div>` : ""}
            ${b.status === "PAID" ? `<div>Paid <strong>${fmtGen(b.payout)} GEN</strong></div>` : ""}
            <div class="row">${batchActions(b, bid)}</div>
          </div>`).join("") || '<p class="muted">No batches yet.</p>'}
      </div>
    </article>`).join("") || '<p class="muted">No campaigns yet — create the first one below.</p>';
}

// --- writes (transactions; demo wallet required) ----------------------------
async function write(label, functionName, args, value = 0n) {
  if (!wallet) { alert("Create + fund the demo wallet first (step 1)."); return; }
  const el = logTx(label, "submitted");
  try {
    const call = { address: CONFIG.contractAddress, functionName, args, value };
    const estimate = await wallet.client.estimateTransactionFeesForWrite(call);
    const hash = await wallet.client.writeContract({
      ...call, fees: { distribution: estimate.distribution, feeValue: estimate.feeValue },
    });
    el.querySelector(".badge").textContent = "pending";
    el.className = "tx tx-pending";
    el.append(` tx ${short(hash)} — waiting for consensus finalization…`);
    const tx = await wallet.client.waitForFinalization({ hash, interval: 3000, retries: 100 });
    const ok = isSuccessful(tx);
    el.className = ok ? "tx tx-finalized" : "tx tx-failed";
    el.querySelector(".badge").textContent = ok ? "finalized" : "failed";
    if (!ok) el.append(` ${tx.statusName ?? ""}/${tx.txExecutionResultName ?? ""}`);
  } catch (e) {
    el.className = "tx tx-failed";
    el.querySelector(".badge").textContent = "failed";
    el.append(` ${e.message}`);
  }
  await refresh();
}

document.addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  const act = btn.dataset.act;
  if (act === "contribute") {
    const amt = prompt("Top-up amount in GEN:", "1");
    if (amt) write(`Top up campaign #${id}`, "contribute", [id], parseGen(amt));
  } else if (act === "submit") {
    const url = prompt("Manifest URL (https://…):", "https://example.com/");
    if (!url) return;
    const summary = prompt("Batch summary:", "Digitized batch manifest");
    const items = prompt("Item count:", "10");
    if (summary && items) write(`Submit batch to #${id}`, "submit_batch", [id, url, summary, Number(items)]);
  } else if (act === "challenge") {
    const c = campaigns[Number(batches[id].campaign_id)];
    const url = prompt("Counter-evidence URL:", "https://www.iana.org/domains/example");
    if (!url) return;
    const reason = prompt("Challenge reason:", "Manifest does not meet the standard");
    if (reason) write(`Challenge batch #${id}`, "challenge_batch", [id, url, reason], BigInt(c.challenge_bond));
  } else if (act === "resubmit") {
    const url = prompt("Corrected manifest URL (must differ):", "https://example.org/");
    if (!url) return;
    const summary = prompt("Updated summary:", "Corrected batch manifest");
    if (summary) write(`Resubmit batch #${id}`, "resubmit_batch", [id, url, summary]);
  } else {
    write(`${act} #${id}`, act, [id]);
  }
});

$("create-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  write("Create campaign", "create_campaign", [
    f.get("title"), f.get("collection"), f.get("standard"),
    parseGen(f.get("reward")), parseGen(f.get("bond")),
    Number(f.get("max_batches")), Number(f.get("duration")),
    Number(f.get("challenge_window")), Number(f.get("correction_window")),
  ], parseGen(f.get("funding")));
});
$("btn-refresh").onclick = refresh;

loadWallet();
refresh();
