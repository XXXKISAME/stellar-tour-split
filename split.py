"""TourSplit — one tourist payment, split on Stellar to guide/photographer/restaurant.

Local prototype for Stellar Hacks: Full Orbit (DoraHacks). Builds payment
intents (destination, amount in XLM, memo hash) that map 1:1 onto Stellar
payment operations in a single transaction. This module is pure logic
(no keys, no network); submit_testnet.py settles it on Stellar testnet.
"""
import hashlib
import json
from dataclasses import dataclass


@dataclass
class Payee:
    role: str
    address: str  # Stellar public key (G...)
    share_bps: int  # basis points, sum must be 10000


def quote(total_usd: float, xlm_price_usd: float, payees: list[Payee], booking_id: str) -> dict:
    if xlm_price_usd <= 0:
        raise ValueError("xlm_price_usd must be positive")
    if sum(p.share_bps for p in payees) != 10_000:
        raise ValueError("shares must sum to 10000 bps")
    total_xlm = round(total_usd / xlm_price_usd, 7)  # Stellar: 7 decimals
    memo_hash = hashlib.sha256(booking_id.encode()).hexdigest()
    ops, allocated = [], 0.0
    for i, p in enumerate(payees):
        if i == len(payees) - 1:
            amount = round(total_xlm - allocated, 7)  # last payee absorbs rounding
        else:
            amount = round(total_xlm * p.share_bps / 10_000, 7)
            allocated += amount
        ops.append({"type": "payment", "role": p.role, "destination": p.address,
                    "asset": "native", "amount_xlm": f"{amount:.7f}"})
    return {"booking_id": booking_id, "total_usd": total_usd,
            "xlm_price_usd": xlm_price_usd, "total_xlm": f"{total_xlm:.7f}",
            "memo_type": "hash", "memo_hash": memo_hash, "operations": ops}


def verify(receipt: dict) -> bool:
    total = sum(float(op["amount_xlm"]) for op in receipt["operations"])
    memo_ok = receipt["memo_hash"] == hashlib.sha256(receipt["booking_id"].encode()).hexdigest()
    return abs(total - float(receipt["total_xlm"])) < 1e-7 and memo_ok


if __name__ == "__main__":
    payees = [Payee("guide", "G" + "A" * 55, 5000),
              Payee("photographer", "G" + "B" * 55, 3000),
              Payee("restaurant", "G" + "C" * 55, 2000)]
    r = quote(120.0, 0.25, payees, "NJ-20261228-001")
    print(json.dumps(r, indent=2))
    print("verify:", verify(r))
