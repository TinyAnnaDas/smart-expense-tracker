"""
Every validation rule enforced by ExpenseCreateSchema.
Each test targets one specific rule — no more, no less.
"""
from datetime import date, timedelta


TODAY = date.today().isoformat()
TOMORROW = (date.today() + timedelta(days=1)).isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()

VALID = {"description": "Coffee", "amount": 3.50, "date": TODAY}


# ---------------------------------------------------------------------------
# description
# ---------------------------------------------------------------------------

def test_description_required(client):
    r = client.post("/api/expenses", json={"amount": 10, "date": TODAY})
    assert r.status_code == 400
    assert r.get_json()["field"] == "description"


def test_description_empty_string_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "description": ""})
    assert r.status_code == 400
    assert r.get_json()["field"] == "description"


def test_description_whitespace_only_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "description": "   "})
    assert r.status_code == 400
    assert r.get_json()["field"] == "description"


def test_description_too_long_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "description": "x" * 201})
    assert r.status_code == 400
    assert r.get_json()["field"] == "description"


def test_description_max_length_accepted(client):
    r = client.post("/api/expenses", json={**VALID, "description": "x" * 200})
    assert r.status_code == 201


# ---------------------------------------------------------------------------
# amount
# ---------------------------------------------------------------------------

def test_amount_required(client):
    r = client.post("/api/expenses", json={"description": "Coffee", "date": TODAY})
    assert r.status_code == 400
    assert r.get_json()["field"] == "amount"


def test_amount_zero_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "amount": 0})
    assert r.status_code == 400
    assert r.get_json()["field"] == "amount"


def test_amount_negative_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "amount": -1})
    assert r.status_code == 400
    assert r.get_json()["field"] == "amount"


def test_amount_positive_accepted(client):
    r = client.post("/api/expenses", json={**VALID, "amount": 0.01})
    assert r.status_code == 201


def test_amount_large_value_accepted(client):
    r = client.post("/api/expenses", json={**VALID, "amount": 99999.99})
    assert r.status_code == 201


# ---------------------------------------------------------------------------
# date
# ---------------------------------------------------------------------------

def test_date_required(client):
    r = client.post("/api/expenses", json={"description": "Coffee", "amount": 3})
    assert r.status_code == 400
    assert r.get_json()["field"] == "date"


def test_future_date_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "date": TOMORROW})
    assert r.status_code == 400
    assert r.get_json()["field"] == "date"


def test_today_accepted(client):
    r = client.post("/api/expenses", json={**VALID, "date": TODAY})
    assert r.status_code == 201


def test_past_date_accepted(client):
    r = client.post("/api/expenses", json={**VALID, "date": YESTERDAY})
    assert r.status_code == 201


# ---------------------------------------------------------------------------
# category
# ---------------------------------------------------------------------------

def test_invalid_category_rejected(client):
    r = client.post("/api/expenses", json={**VALID, "category": "Nonsense"})
    assert r.status_code == 400
    assert r.get_json()["field"] == "category"


def test_valid_categories_accepted(client):
    valid_cats = ["Food", "Transport", "Entertainment", "Health", "Shopping", "Utilities", "Other"]
    for cat in valid_cats:
        r = client.post("/api/expenses", json={**VALID, "description": f"Test {cat}", "category": cat})
        assert r.status_code == 201, f"Expected 201 for category '{cat}', got {r.status_code}"


def test_omitting_category_accepted(client):
    """Category is optional — AI fills it in (falls back to Other in test config)."""
    r = client.post("/api/expenses", json=VALID)
    assert r.status_code == 201
    assert r.get_json()["category"] == "Other"


# ---------------------------------------------------------------------------
# error response shape
# ---------------------------------------------------------------------------

def test_error_response_has_error_and_field(client):
    r = client.post("/api/expenses", json={**VALID, "amount": -5})
    body = r.get_json()
    assert "error" in body
    assert "field" in body
    assert isinstance(body["error"], str)
    assert body["field"] == "amount"
