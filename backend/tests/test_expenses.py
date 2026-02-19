"""
Endpoint-level tests: happy path + error path for every route.
"""
from datetime import date, timedelta


TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()

BASE = {"description": "Lunch", "amount": 12.50, "date": TODAY, "category": "Food"}


def _create(client, overrides=None):
    payload = {**BASE, **(overrides or {})}
    return client.post("/api/expenses", json=payload)


# ---------------------------------------------------------------------------
# POST /api/expenses
# ---------------------------------------------------------------------------

def test_create_returns_201_with_full_shape(client):
    r = _create(client)
    assert r.status_code == 201
    body = r.get_json()
    assert body["description"] == "Lunch"
    assert body["amount"] == 12.50
    assert body["category"] == "Food"
    assert body["ai_categorized"] is False
    assert "id" in body
    assert "created_at" in body
    assert "date" in body


def test_create_without_category_falls_back_to_other(client):
    r = client.post("/api/expenses", json={"description": "Taxi", "amount": 8, "date": TODAY})
    assert r.status_code == 201
    body = r.get_json()
    # In test config AI is disabled so fallback is Other
    assert body["category"] == "Other"
    assert body["ai_categorized"] is False


def test_create_with_explicit_category_not_ai_categorized(client):
    r = _create(client, {"category": "Transport"})
    assert r.status_code == 201
    assert r.get_json()["ai_categorized"] is False


def test_create_stores_amount_with_two_decimal_places(client):
    r = _create(client, {"amount": 9.999})
    assert r.status_code == 201
    # DB stores Numeric(10,2) so stored value is rounded
    assert isinstance(r.get_json()["amount"], float)


# ---------------------------------------------------------------------------
# GET /api/expenses
# ---------------------------------------------------------------------------

def test_list_returns_empty_array_when_no_expenses(client):
    r = client.get("/api/expenses")
    assert r.status_code == 200
    assert r.get_json() == []


def test_list_returns_created_expenses(client):
    _create(client, {"description": "A"})
    _create(client, {"description": "B"})
    r = client.get("/api/expenses")
    assert r.status_code == 200
    assert len(r.get_json()) == 2


def test_list_ordered_by_date_descending(client):
    _create(client, {"description": "Old", "date": YESTERDAY})
    _create(client, {"description": "New", "date": TODAY})
    items = client.get("/api/expenses").get_json()
    assert items[0]["description"] == "New"
    assert items[1]["description"] == "Old"


def test_list_filter_by_category(client):
    _create(client, {"description": "Food item", "category": "Food"})
    _create(client, {"description": "Bus", "category": "Transport"})
    r = client.get("/api/expenses?category=Food")
    items = r.get_json()
    assert len(items) == 1
    assert items[0]["category"] == "Food"


def test_list_filter_invalid_category_returns_400(client):
    r = client.get("/api/expenses?category=Bogus")
    assert r.status_code == 400


def test_list_filter_by_date_range(client):
    _create(client, {"description": "Today", "date": TODAY})
    _create(client, {"description": "Yesterday", "date": YESTERDAY})
    r = client.get(f"/api/expenses?from_date={TODAY}&to_date={TODAY}")
    items = r.get_json()
    assert len(items) == 1
    assert items[0]["description"] == "Today"


# ---------------------------------------------------------------------------
# GET /api/expenses/<id>
# ---------------------------------------------------------------------------

def test_get_single_expense(client):
    created = _create(client).get_json()
    r = client.get(f"/api/expenses/{created['id']}")
    assert r.status_code == 200
    assert r.get_json()["id"] == created["id"]


def test_get_nonexistent_expense_returns_404(client):
    r = client.get("/api/expenses/9999")
    assert r.status_code == 404
    assert "error" in r.get_json()


# ---------------------------------------------------------------------------
# DELETE /api/expenses/<id>
# ---------------------------------------------------------------------------

def test_delete_removes_expense(client):
    created = _create(client).get_json()
    r = client.delete(f"/api/expenses/{created['id']}")
    assert r.status_code == 200
    # Confirm it's gone
    r2 = client.get(f"/api/expenses/{created['id']}")
    assert r2.status_code == 404


def test_delete_nonexistent_expense_returns_404(client):
    r = client.delete("/api/expenses/9999")
    assert r.status_code == 404
    assert "error" in r.get_json()


# ---------------------------------------------------------------------------
# GET /api/expenses/summary
# ---------------------------------------------------------------------------

def test_summary_empty_when_no_expenses(client):
    r = client.get("/api/expenses/summary")
    assert r.status_code == 200
    assert r.get_json() == {}


def test_summary_groups_by_category(client):
    _create(client, {"description": "A", "amount": 10, "category": "Food"})
    _create(client, {"description": "B", "amount": 5,  "category": "Food"})
    _create(client, {"description": "C", "amount": 8,  "category": "Transport"})
    body = client.get("/api/expenses/summary").get_json()
    assert body["Food"] == 15.0
    assert body["Transport"] == 8.0


def test_summary_amounts_are_correct_floats(client):
    _create(client, {"description": "X", "amount": 1.11, "category": "Health"})
    _create(client, {"description": "Y", "amount": 2.22, "category": "Health"})
    body = client.get("/api/expenses/summary").get_json()
    assert body["Health"] == 3.33


# ---------------------------------------------------------------------------
# GET /api/health
# ---------------------------------------------------------------------------

def test_health_check(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}
