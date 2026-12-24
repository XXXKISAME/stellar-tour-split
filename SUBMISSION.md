# DoraHacks submission copy — TourSplit

- **Project name:** TourSplit
- **Tagline:** One tourist payment, split atomically on Stellar to guide, photographer, and restaurant.
- **GitHub:** https://github.com/XXXKISAME/stellar-tour-split
- **Testnet tx:** 3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5
- **Explorer:** https://stellar.expert/explorer/testnet/tx/3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5

## Description (paste into BUIDL form)

Independent local tour operators split every booking by hand: the guide gets
half, the photographer a cut, the restaurant its share — in cash, with no
receipt anyone can verify. TourSplit turns one tourist payment into a single
Stellar transaction with one payment operation per payee, plus a memo hash
(SHA-256 of the booking id) that ties the on-chain payment to the booking
record. The split is atomic — either every payee is paid or nobody is —
auditable by anyone with the booking id, settled in seconds, for 300 stroops
total in our testnet proof.

Working proof on Stellar testnet (Friendbot-funded, no real funds): booking
NJ-20261228-001, a $120 tour at $0.25/XLM = 480 XLM, split guide 50% (240
XLM), photographer 30% (144 XLM), restaurant 20% (96 XLM) in one transaction
with 3 payment operations and a hash memo. Tx:
3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5
(ledger 6419210). Verify:
https://stellar.expert/explorer/testnet/tx/3a85ecd0360d0230461749a275c6e7b75d538981d1c22f65a0dffaebdae4b2b5

How to run: `python3 split.py` (quote-engine demo, no dependencies);
`pip install -r requirements.txt && python3 -m pytest -q` (3 tests);
`python3 submit_testnet.py` reproduces the on-chain split on testnet with
fresh Friendbot-funded accounts and prints a new tx hash. The submit script
hard-codes the testnet Horizon URL and network passphrase, so it can never
touch mainnet.

Built with Python + stellar-sdk. Roadmap: USDC asset support, QR payment
requests at booking, operator dashboard matching bookings to memo hashes,
and anchor/off-ramp cash-out for payees.
