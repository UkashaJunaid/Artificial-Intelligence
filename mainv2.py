import csv
import pandas as pd
from sklearn.linear_model import LinearRegression

PRODUCTS_FILE = "products.csv"
TRANSACTIONS_FILE = "transactions.csv"
TRAIN_DATA_FILE = "train.csv"


def create_files():
    try:
        with open(PRODUCTS_FILE, "r") as file:
            pass
    except FileNotFoundError:
        with open(PRODUCTS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["product_id", "name", "quantity", "reorder_level"])
            for item_id in range(1, 11):
                writer.writerow([item_id, f"Product {item_id}", 100, 20])


    try:
        with open(TRANSACTIONS_FILE, "r") as file:
            pass
    except FileNotFoundError:
        with open(TRANSACTIONS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "product_id", "type", "quantity", "note"])


def read_products():
    return pd.read_csv(PRODUCTS_FILE)


def save_products(products):
    products.to_csv(PRODUCTS_FILE, index=False)


def add_transaction(date_text, product_id, transaction_type, quantity, note):
    with open(TRANSACTIONS_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([date_text, product_id, transaction_type, quantity, note])


def show_inventory():
    products = read_products()
    print("\n--- CURRENT INVENTORY ---")
    print(products.to_string(index=False))

    low_stock = products[products["quantity"] <= products["reorder_level"]]
    if len(low_stock) > 0:
        print("\nLow stock warning (at or below reorder level):")
        print(low_stock[["product_id", "name", "quantity"]].to_string(index=False))


def change_stock(transaction_type):
    products = read_products()
    try:
        product_id = int(input("Enter product ID: "))
        quantity = int(input("Enter quantity: "))
        date_text = input("Enter date (e.g. 2026-12-17): ").strip()

        if date_text == "":
            date_text = "N/A"

        if quantity <= 0:
            print("Quantity must be greater than 0.")
            return


        found_index = None
        for i in range(len(products)):
            if products.loc[i, "product_id"] == product_id:
                found_index = i
                break

        if found_index is None:
            print("Product ID not found.")
            return

        current_qty = products.loc[found_index, "quantity"]

        if transaction_type == "STOCK OUT" and quantity > current_qty:
            print("Not enough stock available.")
            return

        if transaction_type == "STOCK IN":
            products.loc[found_index, "quantity"] = current_qty + quantity
        else:
            products.loc[found_index, "quantity"] = current_qty - quantity

        save_products(products)
        add_transaction(date_text, product_id, transaction_type, quantity, "Manual entry")
        print("Inventory updated!")

    except ValueError:
        print("Please enter valid numbers for product ID and quantity.")


def show_transactions():
    try:
        transactions = pd.read_csv(TRANSACTIONS_FILE)
        if len(transactions) == 0:
            print("\nNo transactions recorded yet.")
        else:
            print("\n--- TRANSACTION HISTORY ---")
            print(transactions.to_string(index=False))
    except FileNotFoundError:
        print("\nTransactions file not found.")
    except pd.errors.EmptyDataError:
        print("\nNo transactions recorded yet.")


def forecast_demand():
    try:
        data = pd.read_csv(TRAIN_DATA_FILE)
    except FileNotFoundError:
        print(f"\n'{TRAIN_DATA_FILE}' not found in the project folder.")
        print("Place the training dataset CSV in the same folder as main.py.")
        return

    try:
        item_id = int(input("Enter item ID (1 to 50): "))
        days = int(input("How many future days to forecast? "))

        if item_id < 1 or item_id > 50 or days < 1:
            print("Enter an item ID between 1 and 50, and days >= 1.")
            return

        item_data = data[data["item"] == item_id].copy()
        if len(item_data) == 0:
            print("No records found for this item ID.")
            return


        daily_sales = item_data.groupby("date", as_index=False)["sales"].sum()
        daily_sales = daily_sales.sort_values("date").reset_index(drop=True)


        daily_sales["day_num"] = daily_sales.index

        X = daily_sales[["day_num"]]
        y = daily_sales["sales"]

        model = LinearRegression()
        model.fit(X, y)

        last_day = int(daily_sales["day_num"].max())
        future_days = pd.DataFrame({
            "day_num": list(range(last_day + 1, last_day + days + 1))
        })

        raw_predictions = model.predict(future_days)
        predictions = []
        for val in raw_predictions:
            rounded = round(float(val))
            if rounded < 0:
                rounded = 0
            predictions.append(rounded)

        print("\n--- DEMAND FORECAST ---")
        print("Item ID:", item_id)
        print("Forecast days:", days)
        print("Estimated total demand:", sum(predictions), "units")
        print("Daily forecast:", predictions)

    except KeyError as err:
        print("Missing expected column in dataset:", err)
    except ValueError:
        print("Please enter valid whole numbers.")


def show_reports():
    products = read_products()
    total_products = len(products)
    total_units = int(products["quantity"].sum())
    low_stock_count = int((products["quantity"] <= products["reorder_level"]).sum())

    print("\n--- INVENTORY REPORT ---")
    print("Total products:", total_products)
    print("Total units in stock:", total_units)
    print("Products needing reorder:", low_stock_count)

    try:
        transactions = pd.read_csv(TRANSACTIONS_FILE)
        if len(transactions) > 0:
            print("\nTransactions by type:")
            print(transactions["type"].value_counts().to_string())
    except (FileNotFoundError, pd.errors.EmptyDataError):
        pass


def main():
    create_files()

    while True:
        print("\n=== INTELLIGENT WAREHOUSE MANAGEMENT ===")
        print("1. View inventory")
        print("2. Stock IN")
        print("3. Stock OUT")
        print("4. View transaction history")
        print("5. Demand forecasting")
        print("6. Inventory report")
        print("0. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            show_inventory()
        elif choice == "2":
            change_stock("STOCK IN")
        elif choice == "3":
            change_stock("STOCK OUT")
        elif choice == "4":
            show_transactions()
        elif choice == "5":
            forecast_demand()
        elif choice == "6":
            show_reports()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()