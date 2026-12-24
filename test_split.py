import pytest
from split import Payee, quote, verify

PAYEES = [Payee("guide", "G" + "A" * 55, 5000),
          Payee("photographer", "G" + "B" * 55, 3000),
          Payee("restaurant", "G" + "C" * 55, 2000)]

def test_split_sums_to_total():
    r = quote(120.0, 0.25, PAYEES, "NJ-1")
    assert r["total_xlm"] == "480.0000000"
    assert [op["amount_xlm"] for op in r["operations"]] == ["240.0000000", "144.0000000", "96.0000000"]
    assert verify(r)

def test_rounding_absorbed():
    r = quote(100.0, 0.333, PAYEES, "NJ-2")
    assert verify(r)

def test_bad_shares_rejected():
    with pytest.raises(ValueError):
        quote(10, 1, [Payee("x", "G" + "A" * 55, 5000)], "NJ-3")
