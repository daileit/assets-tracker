"""Tests for the Assets Tracker API."""
import pytest


# ──────────────────────────────────────────────────────────────────────────────
# Health check
# ──────────────────────────────────────────────────────────────────────────────


def test_health_check(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


# ──────────────────────────────────────────────────────────────────────────────
# CRUD – Cash asset
# ──────────────────────────────────────────────────────────────────────────────


def test_create_cash_asset(client):
    payload = {
        "name": "Savings Account",
        "asset_type": "cash",
        "amount": 5000.0,
        "currency": "USD",
        "details": {"bank_name": "First National Bank"},
    }
    resp = client.post("/assets", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Savings Account"
    assert data["asset_type"] == "cash"
    assert float(data["amount"]) == 5000.0
    assert data["currency"] == "USD"
    assert data["id"] is not None


def test_create_gold_asset(client):
    payload = {
        "name": "Gold Bar",
        "asset_type": "gold",
        "amount": 3000.0,
        "currency": "USD",
        "details": {"weight_grams": 50.0, "purity": 999.9, "gold_type": "bar"},
    }
    resp = client.post("/assets", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["asset_type"] == "gold"
    assert data["details"]["weight_grams"] == 50.0


def test_create_term_deposit_asset(client):
    payload = {
        "name": "6-month TD",
        "asset_type": "term_deposit",
        "amount": 10000.0,
        "currency": "VND",
        "details": {
            "principal": 10000.0,
            "interest_rate": 5.5,
            "start_date": "2026-01-01",
            "maturity_date": "2026-07-01",
            "bank_name": "VCB",
        },
    }
    resp = client.post("/assets", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["asset_type"] == "term_deposit"
    assert data["currency"] == "VND"


def test_create_fund_cert_asset(client):
    payload = {
        "name": "VNINDEX Fund",
        "asset_type": "fund_cert",
        "amount": 2500.0,
        "currency": "VND",
        "details": {"fund_name": "VFMVF1", "units": 1000.0, "nav_per_unit": 2.5},
    }
    resp = client.post("/assets", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["asset_type"] == "fund_cert"
    assert data["details"]["fund_name"] == "VFMVF1"


def test_create_loan_given_asset(client):
    payload = {
        "name": "Loan to Friend",
        "asset_type": "loan",
        "amount": 2000.0,
        "currency": "USD",
        "details": {
            "principal": 2000.0,
            "interest_rate": 3.0,
            "start_date": "2026-01-01",
            "end_date": "2027-01-01",
            "counterparty": "Alice",
            "direction": "given",
        },
    }
    resp = client.post("/assets", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["asset_type"] == "loan"
    assert data["details"]["direction"] == "given"


def test_create_loan_received_asset(client):
    payload = {
        "name": "Bank Loan",
        "asset_type": "loan",
        "amount": 15000.0,
        "currency": "USD",
        "details": {
            "principal": 15000.0,
            "interest_rate": 6.5,
            "start_date": "2025-06-01",
            "end_date": "2030-06-01",
            "counterparty": "Big Bank",
            "direction": "received",
        },
    }
    resp = client.post("/assets", json=payload)
    assert resp.status_code == 201


# ──────────────────────────────────────────────────────────────────────────────
# Read / list
# ──────────────────────────────────────────────────────────────────────────────


def test_list_assets_empty(client):
    resp = client.get("/assets")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_assets(client):
    client.post("/assets", json={"name": "Cash 1", "asset_type": "cash", "amount": 100.0, "currency": "USD"})
    client.post("/assets", json={"name": "Cash 2", "asset_type": "cash", "amount": 200.0, "currency": "USD"})
    resp = client.get("/assets")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_list_assets_filter_by_type(client):
    client.post("/assets", json={"name": "Cash 1", "asset_type": "cash", "amount": 100.0, "currency": "USD"})
    client.post("/assets", json={"name": "Gold 1", "asset_type": "gold", "amount": 500.0, "currency": "USD",
                                  "details": {"weight_grams": 10, "purity": 999.9, "gold_type": "coin"}})
    resp = client.get("/assets?asset_type=cash")
    assert resp.status_code == 200
    assets = resp.json()
    assert all(a["asset_type"] == "cash" for a in assets)
    assert len(assets) == 1


def test_list_assets_filter_by_currency(client):
    client.post("/assets", json={"name": "USD Cash", "asset_type": "cash", "amount": 100.0, "currency": "USD"})
    client.post("/assets", json={"name": "VND Cash", "asset_type": "cash", "amount": 50000.0, "currency": "VND"})
    resp = client.get("/assets?currency=VND")
    assert resp.status_code == 200
    assets = resp.json()
    assert len(assets) == 1
    assert assets[0]["currency"] == "VND"


def test_get_asset_by_id(client):
    create_resp = client.post("/assets", json={"name": "My Cash", "asset_type": "cash", "amount": 100.0, "currency": "USD"})
    asset_id = create_resp.json()["id"]
    resp = client.get(f"/assets/{asset_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == asset_id


def test_get_asset_not_found(client):
    resp = client.get("/assets/9999")
    assert resp.status_code == 404


# ──────────────────────────────────────────────────────────────────────────────
# Update
# ──────────────────────────────────────────────────────────────────────────────


def test_update_asset(client):
    create_resp = client.post("/assets", json={"name": "Old Name", "asset_type": "cash", "amount": 100.0, "currency": "USD"})
    asset_id = create_resp.json()["id"]

    resp = client.put(f"/assets/{asset_id}", json={"name": "New Name", "amount": 200.0})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "New Name"
    assert float(data["amount"]) == 200.0


def test_update_asset_currency_uppercased(client):
    create_resp = client.post("/assets", json={"name": "Cash", "asset_type": "cash", "amount": 100.0, "currency": "USD"})
    asset_id = create_resp.json()["id"]
    resp = client.put(f"/assets/{asset_id}", json={"currency": "eur"})
    assert resp.status_code == 200
    assert resp.json()["currency"] == "EUR"


def test_update_asset_not_found(client):
    resp = client.put("/assets/9999", json={"amount": 500.0})
    assert resp.status_code == 404


# ──────────────────────────────────────────────────────────────────────────────
# Delete
# ──────────────────────────────────────────────────────────────────────────────


def test_delete_asset(client):
    create_resp = client.post("/assets", json={"name": "Temp", "asset_type": "cash", "amount": 1.0, "currency": "USD"})
    asset_id = create_resp.json()["id"]

    del_resp = client.delete(f"/assets/{asset_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/assets/{asset_id}")
    assert get_resp.status_code == 404


def test_delete_asset_not_found(client):
    resp = client.delete("/assets/9999")
    assert resp.status_code == 404


# ──────────────────────────────────────────────────────────────────────────────
# Portfolio summary
# ──────────────────────────────────────────────────────────────────────────────


def test_portfolio_summary_empty(client):
    resp = client.get("/assets/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_assets"] == 0
    assert data["by_type"] == []


def test_portfolio_summary(client):
    client.post("/assets", json={"name": "C1", "asset_type": "cash", "amount": 1000.0, "currency": "USD"})
    client.post("/assets", json={"name": "C2", "asset_type": "cash", "amount": 2000.0, "currency": "USD"})
    client.post("/assets", json={"name": "G1", "asset_type": "gold", "amount": 500.0, "currency": "USD",
                                  "details": {"weight_grams": 5, "purity": 999.9, "gold_type": "coin"}})

    resp = client.get("/assets/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_assets"] == 3

    by_type = {entry["asset_type"]: entry for entry in data["by_type"]}
    assert by_type["cash"]["count"] == 2
    assert by_type["cash"]["total_amount"] == 3000.0
    assert by_type["gold"]["count"] == 1


# ──────────────────────────────────────────────────────────────────────────────
# Portfolio evaluation
# ──────────────────────────────────────────────────────────────────────────────


def test_portfolio_evaluate_empty(client):
    resp = client.get("/assets/evaluate")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_assets"] == 0
    assert data["total_value_by_currency"] == {}
    assert data["net_value_by_currency"] == {}


def test_portfolio_evaluate_net_value(client):
    # Assets: $5000 cash + $3000 gold = $8000 gross
    client.post("/assets", json={"name": "Cash", "asset_type": "cash", "amount": 5000.0, "currency": "USD"})
    client.post("/assets", json={"name": "Gold", "asset_type": "gold", "amount": 3000.0, "currency": "USD",
                                  "details": {"weight_grams": 30, "purity": 999.9, "gold_type": "bar"}})
    # Liability: $2000 received loan
    client.post("/assets", json={
        "name": "Bank Loan",
        "asset_type": "loan",
        "amount": 2000.0,
        "currency": "USD",
        "details": {
            "principal": 2000.0,
            "interest_rate": 5.0,
            "start_date": "2026-01-01",
            "end_date": "2027-01-01",
            "counterparty": "Bank",
            "direction": "received",
        },
    })

    resp = client.get("/assets/evaluate")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_assets"] == 3
    assert data["total_value_by_currency"]["USD"] == 10000.0
    assert data["net_value_by_currency"]["USD"] == 8000.0  # 10000 - 2000 liability


def test_portfolio_evaluate_given_loan_not_subtracted(client):
    client.post("/assets", json={"name": "Cash", "asset_type": "cash", "amount": 1000.0, "currency": "USD"})
    client.post("/assets", json={
        "name": "Given Loan",
        "asset_type": "loan",
        "amount": 500.0,
        "currency": "USD",
        "details": {
            "principal": 500.0,
            "interest_rate": 3.0,
            "start_date": "2026-01-01",
            "end_date": "2027-01-01",
            "counterparty": "Friend",
            "direction": "given",
        },
    })
    resp = client.get("/assets/evaluate")
    assert resp.status_code == 200
    data = resp.json()
    # Given loans are assets, not liabilities
    assert data["net_value_by_currency"]["USD"] == 1500.0


def test_currency_auto_uppercased_on_create(client):
    resp = client.post("/assets", json={"name": "Euro Cash", "asset_type": "cash", "amount": 500.0, "currency": "eur"})
    assert resp.status_code == 201
    assert resp.json()["currency"] == "EUR"
