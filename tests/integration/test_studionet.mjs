// Integration test against live GenLayer Studionet (real consensus,
// real web fetch + LLM verdict). Deploys a FRESH FolioFund from a
// throwaway account funded by the simulation faucet, then runs:
// create campaign -> submit batch -> review -> assert closed verdict.
// Run: npm run test:integration   (~2-5 min; Studionet queue varies)
import { readFileSync } from "node:fs";
import { createAccount, createClient, isSuccessful } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const RPC = "https://studio.genlayer.com/api";
const GEN = 10n ** 18n;
const account = createAccount();
const client = createClient({ chain: studionet, account });
console.log("throwaway account:", account.address);

const fund = await fetch(RPC, {
  method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "sim_fundAccount",
    params: [account.address, Number(20n * GEN)] }),
}).then((r) => r.json());
if (fund.error) throw new Error("faucet failed: " + JSON.stringify(fund.error));

async function send(label, call) {
  const estimate = await client.estimateTransactionFeesForWrite(call);
  const hash = await client.writeContract({
    ...call, fees: { distribution: estimate.distribution, feeValue: estimate.feeValue },
  });
  const tx = await client.waitForFinalization({ hash, interval: 3000, retries: 100 });
  if (!isSuccessful(tx)) throw new Error(`${label} failed: ${tx.statusName}`);
  console.log(label, "OK", hash);
  return tx;
}

const code = readFileSync(new URL("../../contracts/folio_fund.py", import.meta.url));
const deployEstimate = await client.estimateTransactionFees();
const deployHash = await client.deployContract({
  code, args: [],
  fees: { distribution: deployEstimate.distribution, feeValue: deployEstimate.feeValue },
});
const deployTx = await client.waitForFinalization({ hash: deployHash, interval: 3000, retries: 100 });
if (!isSuccessful(deployTx)) throw new Error("deploy failed");
const address = deployTx.data?.contract_address ?? deployTx.to_address;
console.log("deployed:", address);

const STANDARD =
  "A valid batch manifest page must contain all three elements: " +
  "(1) it states the domain is for use in documentation examples; " +
  "(2) it states no permission is needed for that use; " +
  "(3) it warns the domain is not a service and should not be relied " +
  "on for testing and monitoring. APPROVE only when all three are " +
  "present. CORRECT when exactly one element is missing. REJECT when " +
  "unrelated or two or more elements are missing. DUPLICATE when the " +
  "same item was already accepted.";

await send("create_campaign", {
  address, functionName: "create_campaign",
  args: ["Integration drive", "Example domains", STANDARD,
    1n * GEN, GEN / 5n, 3, 3600, 60, 3600],
  value: 3n * GEN,
});
await send("submit_batch", {
  address, functionName: "submit_batch",
  args: [0, "https://example.com/", "Example Domain manifest", 1],
});
await send("review_batch", { address, functionName: "review_batch", args: [0] });

const batch = await client.readContract({ address, functionName: "get_batch", args: [0] });
console.log("verdict:", batch.verdict, "| status:", batch.status, "|", batch.verdict_reason);
if (!["APPROVE", "CORRECT", "REJECT", "DUPLICATE"].includes(batch.verdict))
  throw new Error("verdict outside closed set");
console.log("integration test PASSED");
