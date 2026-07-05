

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)


OFF_USER_AGENT = "InventoryManagementSystem/1.0 (student@example.com)"
OFF_BASE_URL = "https://world.openfoodfacts.org"


inventory = [
    {
        "id": 1,
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "barcode": "0025293001165",
        "ingredients_text": "Filtered water, almonds, cane sugar",
        "price": 3.99,
        "stock": 25
    },
    {
        "id": 2,
        "product_name": "Peanut Butter",
        "brands": "Skippy",
        "barcode": "0037600102301",
        "ingredients_text": "Roasted peanuts, sugar, salt",
        "price": 4.50,
        "stock": 15
    }
]


def _next_id():
    
    if not inventory:
        return 1
    return max(item["id"] for item in inventory) + 1


def _find_item(item_id):
    
    return next((item for item in inventory if item["id"] == item_id), None)



@app.route("/inventory", methods=["GET"])
def get_inventory():
    
    return jsonify(inventory), 200


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_item(item_id):
    
    item = _find_item(item_id)
    if item is None:
        return jsonify({"error": f"Item with id {item_id} not found"}), 404
    return jsonify(item), 200


@app.route("/inventory", methods=["POST"])
def add_item():
   
    data = request.get_json(silent=True)
    if not data or not data.get("product_name"):
        return jsonify({"error": "product_name is required"}), 400

    new_item = {
        "id": _next_id(),
        "product_name": data.get("product_name"),
        "brands": data.get("brands", ""),
        "barcode": data.get("barcode", ""),
        "ingredients_text": data.get("ingredients_text", ""),
        "price": data.get("price", 0.0),
        "stock": data.get("stock", 0)
    }
    inventory.append(new_item)
    return jsonify(new_item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_item(item_id):
    
    item = _find_item(item_id)
    if item is None:
        return jsonify({"error": f"Item with id {item_id} not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No update data provided"}), 400

    updatable_fields = (
        "product_name", "brands", "barcode", "ingredients_text", "price", "stock"
    )
    for key in updatable_fields:
        if key in data:
            item[key] = data[key]

    return jsonify(item), 200


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    
    item = _find_item(item_id)
    if item is None:
        return jsonify({"error": f"Item with id {item_id} not found"}), 404

    inventory.remove(item)
    return jsonify({"message": f"Item {item_id} deleted"}), 200



@app.route("/inventory/lookup/<barcode>", methods=["GET"])
def lookup_barcode(barcode):
    
    url = f"{OFF_BASE_URL}/api/v2/product/{barcode}.json"
    headers = {"User-Agent": OFF_USER_AGENT}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        return jsonify({"error": f"Could not reach OpenFoodFacts: {exc}"}), 502

    data = response.json()
    if data.get("status") != 1:
        return jsonify({"error": f"No product found for barcode {barcode}"}), 404

    product = data.get("product", {})
    result = {
        "product_name": product.get("product_name", "Unknown"),
        "brands": product.get("brands", ""),
        "barcode": barcode,
        "ingredients_text": product.get("ingredients_text", "")
    }
    return jsonify(result), 200


if __name__ == "__main__":
    app.run(debug=True)