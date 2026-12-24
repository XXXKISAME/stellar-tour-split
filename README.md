# TourSplit — one tourist payment, split on Stellar

**Stellar Hacks: Full Orbit (DoraHacks) entry.**

Independent local tour operators split every booking by hand: the guide gets
half, the photographer a cut, the restaurant its share — in cash, with no
receipt anyone can verify. TourSplit turns one tourist payment into **a
single Stellar transaction with one payment operation per payee**, plus a
memo hash that ties the on-chain payment to the booking record. Atomic,
auditable, settled in seconds, for a fraction of a cent in fees.

## Live testnet proof ✅

A real multi-operation split already settled on Stellar **testnet**
(Friendbot-funded, no real funds):

- **Tx hash:** `3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5`
- **Explorer:** https://stellar.expert/explorer/testnet/tx/3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5
- **Horizon:** https://horizon-testnet.stellar.org/transactions/3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5
- Ledger `6419210`, `operation_count: 3`, fee charged 300 stroops total.
- Booking `NJ-20261228-001`: $120 tour at $0.25/XLM = **480 XLM**, split
  guide 50% → 240 XLM, photographer 30% → 144 XLM, restaurant 20% → 96 XLM.
- Memo (hash) = `SHA-256("NJ-20261228-001")`
  = `8252697d2e95c7cb43c05988fc56609c664f9e419dc73eea8a9bbfea602d317f`,
  so anyone with the booking id can verify the payment on-chain.
- Full public receipt: [`testnet-receipt.json`](testnet-receipt.json).

## How it works

1. `split.py` — the quote engine (pure Python, no keys, no network):
   USD total → XLM at a given price, basis-point shares that must sum to
   10,000, 7-decimal Stellar precision with rounding absorbed by the last
   payee, SHA-256 memo hash of the booking id, and receipt verification
   (`verify()` re-checks the split sums to the total and the memo matches).
2. `submit_testnet.py` — builds the actual Stellar transaction: creates and
   Friendbot-funds testnet accounts, appends one payment operation per
   payee, attaches the memo hash, signs and submits via Horizon testnet.
   The Horizon URL and network passphrase are hard-coded to **testnet** —
   this script cannot touch mainnet or real money.

## Run it

```bash
# 1) Quote engine demo (no dependencies)
python3 split.py

# 2) Tests
pip install pytest
python3 -m pytest -q        # 3 passed

# 3) Reproduce the on-chain split on testnet (free, Friendbot-funded)
pip install stellar-sdk     # or: pip install -r requirements.txt
python3 submit_testnet.py   # prints a fresh tx hash + explorer link
```

Each run of `submit_testnet.py` creates fresh testnet accounts and settles a
new split, writing `testnet-receipt.json` (public) and `.testnet-keys.json`
(testnet-only secrets, gitignored).

## Why Stellar

- **Multi-operation transactions** make the split atomic: either every
  payee is paid or nobody is — no partial cash hand-offs.
- **Memo hash** binds the payment to an off-chain booking without putting
  personal data on-chain.
- Fees of ~100 stroops per operation and ~5-second finality fit small,
  frequent tour payments; XLM (or a stablecoin asset later) removes the
  cash-handling and change-making problem entirely.

## Roadmap

- Stablecoin (USDC) asset support so payees aren't exposed to XLM volatility.
- QR-code payment request the tourist scans at booking; operator dashboard
  listing bookings matched to on-chain memo hashes.
- Anchor/off-ramp integration so guide/photographer/restaurant can cash out
  locally.

## License

MIT
