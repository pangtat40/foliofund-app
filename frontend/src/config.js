// Typed deployment config (schema inspected via genvm-lint schema +
// live readContract before wiring this UI).
export const CONFIG = {
  chainId: 61999,
  chainName: "GenLayer Studionet",
  rpcUrl: "https://studio.genlayer.com/api",
  contractAddress: "0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3",
  explorerUrl:
    "https://explorer-studio.genlayer.com/address/0xA38fb625cC80dDBef01ae33100A7814CCccaEFf3",
  repoUrl: "https://github.com/pangtat40/foliofund-app",
  // Write methods (payable marked): create_campaign*, contribute*,
  // submit_batch, review_batch, resubmit_batch, challenge_batch*,
  // adjudicate_challenge, finalize_batch, expire_batch, close_campaign,
  // finalize_close, claim_refund. Views: campaign_count, batch_count,
  // get_campaign, get_batch, get_log, contract_balance.
};
