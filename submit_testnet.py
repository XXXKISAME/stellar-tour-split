"""Submit a TourSplit payment to Stellar TESTNET (free, Friendbot-funded).

Creates 4 fresh testnet accounts (payer, guide, photographer, restaurant),
funds each via Friendbot, then submits ONE transaction containing three
payment operations (the split) plus a memo hash of the booking id.

Testnet only: the Horizon URL and network passphrase are hard-coded to
testnet, so this script can never touch mainnet or real funds.

Usage:
    pip install stellar-sdk
    python3 submit_testnet.py

Writes:
    testnet-receipt.json  public receipt (addresses, amounts, tx hash)
    .testnet-keys.json    testnet secret keys (gitignored; testnet only)
"""
import json
import urllib.request

from stellar_sdk import Asset, Keypair, Network, Server, TransactionBuilder

from split import Payee, quote, verify

HORIZON_TESTNET = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"
BOOKING_ID = "NJ-20261228-001"
TOTAL_USD = 120.0
XLM_PRICE_USD = 0.25


def friendbot_fund(public_key: str) -> None:
    url = f"{FRIENDBOT}/?addr={public_key}"
    req = urllib.request.Request(url, headers={"User-Agent": "TourSplit/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read().decode()
        if resp.status != 200:
            raise RuntimeError(f"Friendbot failed for {public_key}: {body[:500]}")


def main() -> None:
    assert "testnet" in HORIZON_TESTNET
    server = Server(HORIZON_TESTNET)

    payer = Keypair.random()
    guide = Keypair.random()
    photographer = Keypair.random()
    restaurant = Keypair.random()
    accounts = {
        "payer": payer,
        "guide": guide,
        "photographer": photographer,
        "restaurant": restaurant,
    }

    for role, kp in accounts.items():
        print(f"Funding {role}: {kp.public_key}")
        friendbot_fund(kp.public_key)

    payees = [
        Payee("guide", guide.public_key, 5000),
        Payee("photographer", photographer.public_key, 3000),
        Payee("restaurant", restaurant.public_key, 2000),
    ]
    receipt = quote(TOTAL_USD, XLM_PRICE_USD, payees, BOOKING_ID)
    assert verify(receipt), "local receipt verification failed"
    print(json.dumps(receipt, indent=2))

    source = server.load_account(payer.public_key)
    builder = TransactionBuilder(
        source_account=source,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=100,
    )
    for op in receipt["operations"]:
        builder.append_payment_op(
            destination=op["destination"],
            asset=Asset.native(),
            amount=op["amount_xlm"],
        )
    builder.add_hash_memo(bytes.fromhex(receipt["memo_hash"]))
    tx = builder.set_timeout(60).build()
    tx.sign(payer)

    response = server.submit_transaction(tx)
    tx_hash = response["hash"]
    print(f"\nSubmitted! tx hash: {tx_hash}")
    print(f"Explorer: https://stellar.expert/explorer/testnet/tx/{tx_hash}")

    public_receipt = {
        "network": "stellar-testnet",
        "horizon": HORIZON_TESTNET,
        "tx_hash": tx_hash,
        "explorer_url": f"https://stellar.expert/explorer/testnet/tx/{tx_hash}",
        "ledger": response.get("ledger"),
        "payer": payer.public_key,
        "receipt": receipt,
    }
    with open("testnet-receipt.json", "w") as f:
        json.dump(public_receipt, f, indent=2)

    # Testnet-only secrets, kept locally (gitignored) so the demo accounts
    # can be inspected/reused. They hold no real value.
    with open(".testnet-keys.json", "w") as f:
        json.dump({role: kp.secret for role, kp in accounts.items()}, f, indent=2)

    print("Wrote testnet-receipt.json and .testnet-keys.json (gitignored)")


if __name__ == "__main__":
    main()
