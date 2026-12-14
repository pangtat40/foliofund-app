"""Scene script for FolioFund demo video. 'spoken' goes to TTS, 'subs' is burned in."""

SCENES = [
    {
        "id": "hook",
        "spoken": "Community archives, funded batch by batch, and judged on-chain. "
                  "This is FolioFund, an Intelligent Contract on GenLayer.",
        "subs": "Community archives, funded batch by batch, judged on-chain. "
                "This is FolioFund, an Intelligent Contract on GenLayer.",
    },
    {
        "id": "wallet",
        "spoken": "Open the app, create a demo wallet in one click, "
                  "and fund it with test tokens from the faucet.",
        "subs": "Open the app, create a demo wallet in one click, "
                "and fund it with test tokens from the faucet.",
    },
    {
        "id": "campaign",
        "spoken": "A sponsor creates a campaign: a digitization goal, "
                  "a budget, and a price for every approved batch.",
        "subs": "A sponsor creates a campaign: a digitization goal, "
                "a budget, and a price per approved batch.",
    },
    {
        "id": "submit",
        "spoken": "An archivist scans the pages, publishes a manifest, "
                  "and submits its URL to the contract.",
        "subs": "An archivist scans the pages, publishes a manifest, "
                "and submits its URL to the contract.",
    },
    {
        "id": "verdict",
        "spoken": "Validators fetch the manifest and an L L M judges the batch: "
                  "approve, correct, reject, or duplicate. Consensus decides.",
        "subs": "Validators fetch the manifest and an LLM judges the batch: "
                "APPROVE, CORRECT, REJECT, or DUPLICATE. Consensus decides.",
    },
    {
        "id": "payout",
        "spoken": "After a bonded challenge window, approved batches finalize "
                  "and the archivist gets paid automatically.",
        "subs": "After a bonded challenge window, approved batches finalize "
                "and the archivist gets paid automatically.",
    },
    {
        "id": "outro",
        "spoken": "Unused funds refund pro-rata to sponsors. FolioFund: "
                  "preserving history, one verified batch at a time. Try it today.",
        "subs": "Unused funds refund pro-rata to sponsors. FolioFund: preserving "
                "history, one verified batch at a time. Try it today.",
    },
]
