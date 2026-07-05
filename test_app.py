"""
Unit tests for the Inventory Management System.
Covers Flask API endpoints (including the OpenFoodFacts lookup route)
and the openfoodfacts.py helper functions. External calls are mocked
with unittest.mock so no real network requests are made during testing.
"""

from unittest.mock import patch, MagicMock
import pytest

import app as flask_app
import openfoodfacts


@pytest.fixture
def client():
    flask_app.app.config["TESTING"] = True
    # Reset inventory before each test so tests don't affect each other.
    flask_app.inventory.clear()
    flask_app.inventory.extend([
        {
            "id": 1,
            "product_name": "Test Milk",
            "brands": "TestBrand",
            "barcode": "1111111111111",
            "ingredients_text": "Water, test stuff",
            "price": 2.5,
            "stock": 10
        }
    ])
    with flask_app.app.test_client() as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# CRUD endpoint tests
# ---------------------------------------------------------------------------

def test_get_all_items(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_get_single_item_found(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    assert response.get_json()["product_name"] == "Test Milk"


def test_get_single_item_not_found(client):
    response = client.get("/inventory/999")
    assert response.status_code == 404


def test_add_item(client):
    payload = {"product_name": "New Item", "price": 5.0, "stock": 3}
    response = client.post("/inventory", json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data["product_name"] == "New Item"
    assert data["id"] == 2


def test_add_item_missing_name(client):
    response = client.post("/inventory", json={"price": 5.0})
    assert response.status_code == 400


def test_update_item(client):
    response = client.patch("/inventory/1", json={"price": 9.99, "stock": 50})
    assert response.status_code == 200
    data = response.get_json()
    assert data["price"] == 9.99
    assert data["stock"] == 50


def test_update_item_not_found(client):
    response = client.patch("/inventory/999", json={"price": 1})
    assert response.status_code == 404


def test_delete_item(client):
    response = client.delete("/inventory/1")
    assert response.status_code == 200
    assert client.get("/inventory/1").status_code == 404


def test_delete_item_not_found(client):
    response = client.delete("/inventory/999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Flask lookup route tests (mocked external call)
# ---------------------------------------------------------------------------

@patch("app.requests.get")
def test_lookup_barcode_found(mock_get, client):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Mock Product",
            "brands": "MockBrand",
            "ingredients_text": "Mock ingredients"
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    response = client.get("/inventory/lookup/1234567890123")
    assert response.status_code == 200
    assert response.get_json()["product_name"] == "Mock Product"


@patch("app.requests.get")
def test_lookup_barcode_not_found(mock_get, client):
    mock_response = MagicMock()
    mock_response.json.return_value = {"status": 0}
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    response = client.get("/inventory/lookup/0000000000000")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# openfoodfacts.py helper function tests (mocked external calls)
# ---------------------------------------------------------------------------

@patch("openfoodfacts.requests.get")
def test_fetch_by_barcode_success(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Mock Product",
            "brands": "MockBrand",
            "ingredients_text": "Mock ingredients"
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    result = openfoodfacts.fetch_by_barcode("1234567890123")
    assert result["product_name"] == "Mock Product"
    assert result["brands"] == "MockBrand"


@patch("openfoodfacts.requests.get")
def test_fetch_by_barcode_not_found(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {"status": 0}
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    result = openfoodfacts.fetch_by_barcode("0000000000000")
    assert result is None


@patch("openfoodfacts.requests.get")
def test_search_by_name(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "products": [
            {"product_name": "Result 1", "brands": "BrandA", "code": "111"},
            {"product_name": "Result 2", "brands": "BrandB", "code": "222"}
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    results = openfoodfacts.search_by_name("milk")
    assert len(results) == 2
    assert results[0]["product_name"] == "Result 1"