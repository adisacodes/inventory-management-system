

import requests

BASE_URL = "https://world.openfoodfacts.org"


HEADERS = {"User-Agent": "InventoryManagementSystem/1.0 (student@example.com)"}


def fetch_by_barcode(barcode):
    
    url = f"{BASE_URL}/api/v2/product/{barcode}.json"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Error contacting OpenFoodFacts: {exc}")
        return None

    data = response.json()
    if data.get("status") != 1:
        return None

    product = data.get("product", {})
    return {
        "product_name": product.get("product_name", "Unknown"),
        "brands": product.get("brands", ""),
        "barcode": barcode,
        "ingredients_text": product.get("ingredients_text", "")
    }


def search_by_name(name, limit=5):
    
    url = f"{BASE_URL}/cgi/search.pl"
    params = {
        "search_terms": name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": limit
    }
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Error contacting OpenFoodFacts: {exc}")
        return []

    data = response.json()
    products = data.get("products", [])
    results = []
    for product in products[:limit]:
        results.append({
            "product_name": product.get("product_name", "Unknown"),
            "brands": product.get("brands", ""),
            "barcode": product.get("code", ""),
            "ingredients_text": product.get("ingredients_text", "")
        })
    return results