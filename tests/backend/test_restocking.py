"""Tests for the restocking endpoints."""


def test_recommendations_zero_budget_is_empty(client):
    data = client.get("/api/restocking/recommendations?budget=0").json()
    assert data["items"] == []
    assert data["total_cost"] == 0


def test_recommendations_stay_within_budget(client):
    data = client.get("/api/restocking/recommendations?budget=20000").json()
    assert data["items"]
    assert data["total_cost"] <= 20000
    assert data["remaining_budget"] == round(20000 - data["total_cost"], 2)
    # Largest shortfall is funded first
    assert data["items"][0]["sku"] == "FLT-405"


def test_negative_budget_rejected(client):
    assert client.get("/api/restocking/recommendations?budget=-1").status_code == 400


def test_place_order_and_list(client):
    resp = client.post("/api/restocking/orders", json={"items": [{"sku": "FLT-405", "quantity": 10}]})
    assert resp.status_code == 201
    order = resp.json()
    assert order["total_cost"] == 124.0  # price comes from the server catalog
    assert order["lead_time_days"] == 14
    listed = client.get("/api/restocking/orders").json()
    assert any(o["id"] == order["id"] for o in listed)


def test_place_order_validation(client):
    assert client.post("/api/restocking/orders", json={"items": []}).status_code == 400
    assert client.post("/api/restocking/orders", json={"items": [{"sku": "NOPE", "quantity": 1}]}).status_code == 400
    assert client.post("/api/restocking/orders", json={"items": [{"sku": "FLT-405", "quantity": 0}]}).status_code == 400
