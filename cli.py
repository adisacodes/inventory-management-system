

import requests
import openfoodfacts

API_URL = "http://127.0.0.1:5000/inventory"


def view_inventory():
    
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Could not reach the API: {exc}")
        return

    items = response.json()
    if not items:
        print("Inventory is empty.")
        return

    print("\n--- Inventory ---")
    for item in items:
        print(f"[{item['id']}] {item['product_name']} "
              f"({item.get('brands', '')}) - "
              f"${item.get('price', 0)} - stock: {item.get('stock', 0)}")


def view_single_item():
    """Print a single item by id."""
    item_id = input("Enter item ID: ").strip()
    if not item_id.isdigit():
        print("Invalid ID.")
        return

    try:
        response = requests.get(f"{API_URL}/{item_id}", timeout=10)
    except requests.RequestException as exc:
        print(f"Could not reach the API: {exc}")
        return

    if response.status_code == 404:
        print("Item not found.")
        return
    response.raise_for_status()
    print(response.json())


def add_item():
    """Prompt for details and add a new inventory item."""
    product_name = input("Product name: ").strip()
    if not product_name:
        print("Product name is required.")
        return

    brands = input("Brand (optional): ").strip()
    barcode = input("Barcode (optional): ").strip()
    ingredients = input("Ingredients (optional): ").strip()

    try:
        price = float(input("Price: ").strip() or 0)
        stock = int(input("Stock quantity: ").strip() or 0)
    except ValueError:
        print("Price/stock must be numbers.")
        return

    payload = {
        "product_name": product_name,
        "brands": brands,
        "barcode": barcode,
        "ingredients_text": ingredients,
        "price": price,
        "stock": stock
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Could not reach the API: {exc}")
        return

    print("Item added:", response.json())


def update_item():
    
    item_id = input("Enter item ID to update: ").strip()
    if not item_id.isdigit():
        print("Invalid ID.")
        return

    price_input = input("New price (leave blank to skip): ").strip()
    stock_input = input("New stock (leave blank to skip): ").strip()

    payload = {}
    if price_input:
        try:
            payload["price"] = float(price_input)
        except ValueError:
            print("Invalid price.")
            return
    if stock_input:
        try:
            payload["stock"] = int(stock_input)
        except ValueError:
            print("Invalid stock.")
            return

    if not payload:
        print("Nothing to update.")
        return

    try:
        response = requests.patch(f"{API_URL}/{item_id}", json=payload, timeout=10)
    except requests.RequestException as exc:
        print(f"Could not reach the API: {exc}")
        return

    if response.status_code == 404:
        print("Item not found.")
        return
    response.raise_for_status()
    print("Item updated:", response.json())


def delete_item():
    
    item_id = input("Enter item ID to delete: ").strip()
    if not item_id.isdigit():
        print("Invalid ID.")
        return

    try:
        response = requests.delete(f"{API_URL}/{item_id}", timeout=10)
    except requests.RequestException as exc:
        print(f"Could not reach the API: {exc}")
        return

    if response.status_code == 404:
        print("Item not found.")
        return
    response.raise_for_status()
    print(response.json().get("message"))


def _prompt_and_add(chosen):
    
    price_input = input("Set price for this item: ").strip()
    stock_input = input("Set stock quantity: ").strip()
    try:
        price = float(price_input) if price_input else 0.0
        stock = int(stock_input) if stock_input else 0
    except ValueError:
        print("Invalid price/stock, item not added.")
        return

    payload = {
        "product_name": chosen["product_name"],
        "brands": chosen.get("brands", ""),
        "barcode": chosen.get("barcode", ""),
        "ingredients_text": chosen.get("ingredients_text", ""),
        "price": price,
        "stock": stock
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Could not reach the API: {exc}")
        return

    print("Item added to inventory:", response.json())


def find_on_api():
    
    choice = input("Search by (1) Barcode or (2) Product name? ").strip()

    if choice == "1":
        barcode = input("Enter barcode: ").strip()
        try:
            response = requests.get(f"{API_URL}/lookup/{barcode}", timeout=10)
        except requests.RequestException as exc:
            print(f"Could not reach the API: {exc}")
            return

        if response.status_code == 404:
            print("No product found for that barcode.")
            return
        response.raise_for_status()
        results = [response.json()]

    elif choice == "2":
        name = input("Enter product name: ").strip()
        results = openfoodfacts.search_by_name(name)
    else:
        print("Invalid choice.")
        return

    if not results:
        print("No results found.")
        return

    print("\n--- OpenFoodFacts Results ---")
    for idx, product in enumerate(results, start=1):
        print(f"{idx}. {product['product_name']} ({product.get('brands', '')}) "
              f"- barcode: {product.get('barcode', 'N/A')}")

    add_choice = input(
        "\nAdd one of these to inventory? Enter number, or press Enter to skip: "
    ).strip()
    if not add_choice.isdigit():
        return

    index = int(add_choice) - 1
    if index < 0 or index >= len(results):
        print("Invalid selection.")
        return

    _prompt_and_add(results[index])


def main():
    menu =""""
    === Inventory Management System CLI ===
    1. View all inventory items
    2. View a single item 
    3. Add a new item
    4. Update item price/stock
    5. Delete an item
    6. Find item on OpenFoodFacts
    0. Exit
    """
   
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()

        if choice == "1":
            view_inventory()
        elif choice == "2":
            view_single_item()
        elif choice == "3":
            add_item()
        elif choice == "4":
            update_item()
        elif choice == "5":
            delete_item()
        elif choice == "6":
            find_on_api()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()