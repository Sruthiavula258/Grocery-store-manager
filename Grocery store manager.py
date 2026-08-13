import sqlite3
from datetime import datetime

# Connect to database
conn = sqlite3.connect("grocery_store.db")
cursor = conn.cursor()

# Create products table
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
)
""")

# Create sales table
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    total_price REAL NOT NULL,
    sale_date TEXT NOT NULL
)
""")

conn.commit()


def add_product():
    name = input("Enter product name: ")
    category = input("Enter category: ")

    try:
        price = float(input("Enter price: "))
        stock = int(input("Enter stock quantity: "))

        if price < 0 or stock < 0:
            print("Price and stock cannot be negative.")
            return

        cursor.execute("""
        INSERT INTO products (name, category, price, stock)
        VALUES (?, ?, ?, ?)
        """, (name, category, price, stock))

        conn.commit()
        print("Product added successfully!")

    except ValueError:
        print("Please enter valid numbers for price and stock.")


def view_products():
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    if not products:
        print("\nNo products available.")
        return

    print("\n" + "=" * 70)
    print(f"{'ID':<5}{'Name':<20}{'Category':<15}{'Price':<12}{'Stock':<10}")
    print("=" * 70)

    for product in products:
        print(
            f"{product[0]:<5}"
            f"{product[1]:<20}"
            f"{product[2]:<15}"
            f"₹{product[3]:<11.2f}"
            f"{product[4]:<10}"
        )

    print("=" * 70)


def search_product():
    name = input("Enter product name to search: ")

    cursor.execute(
        "SELECT * FROM products WHERE name LIKE ?",
        ('%' + name + '%',)
    )

    products = cursor.fetchall()

    if not products:
        print("Product not found.")
        return

    print("\nSearch Results:")
    print("-" * 60)

    for product in products:
        print(
            f"ID: {product[0]} | "
            f"Name: {product[1]} | "
            f"Category: {product[2]} | "
            f"Price: ₹{product[3]:.2f} | "
            f"Stock: {product[4]}"
        )


def update_stock():
    try:
        product_id = int(input("Enter product ID: "))
        new_stock = int(input("Enter new stock quantity: "))

        if new_stock < 0:
            print("Stock cannot be negative.")
            return

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            print("Product not found.")
            return

        cursor.execute(
            "UPDATE products SET stock = ? WHERE id = ?",
            (new_stock, product_id)
        )

        conn.commit()
        print("Stock updated successfully!")

    except ValueError:
        print("Please enter valid numbers.")


def sell_product():
    try:
        product_id = int(input("Enter product ID: "))
        quantity = int(input("Enter quantity to sell: "))

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            print("Product not found.")
            return

        product_name = product[1]
        price = product[3]
        stock = product[4]

        if quantity > stock:
            print(f"Not enough stock. Available stock: {stock}")
            return

        total_price = price * quantity
        remaining_stock = stock - quantity

        cursor.execute(
            "UPDATE products SET stock = ? WHERE id = ?",
            (remaining_stock, product_id)
        )

        cursor.execute("""
        INSERT INTO sales
        (product_name, quantity, total_price, sale_date)
        VALUES (?, ?, ?, ?)
        """, (
            product_name,
            quantity,
            total_price,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()

        print("\nSale completed successfully!")
        print(f"Product: {product_name}")
        print(f"Quantity: {quantity}")
        print(f"Total: ₹{total_price:.2f}")

    except ValueError:
        print("Please enter valid numbers.")


def view_sales():
    cursor.execute("SELECT * FROM sales ORDER BY id DESC")
    sales = cursor.fetchall()

    if not sales:
        print("\nNo sales recorded.")
        return

    print("\n" + "=" * 80)
    print(f"{'ID':<5}{'Product':<20}{'Quantity':<10}{'Total':<15}{'Date':<25}")
    print("=" * 80)

    for sale in sales:
        print(
            f"{sale[0]:<5}"
            f"{sale[1]:<20}"
            f"{sale[2]:<10}"
            f"₹{sale[3]:<14.2f}"
            f"{sale[4]:<25}"
        )

    print("=" * 80)


def total_sales():
    cursor.execute("SELECT SUM(total_price) FROM sales")
    result = cursor.fetchone()[0]

    total = result if result else 0

    print(f"\nTotal Sales: ₹{total:.2f}")


def delete_product():
    try:
        product_id = int(input("Enter product ID to delete: "))

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            print("Product not found.")
            return

        confirmation = input(
            f"Are you sure you want to delete '{product[1]}'? (yes/no): "
        )

        if confirmation.lower() == "yes":
            cursor.execute(
                "DELETE FROM products WHERE id = ?",
                (product_id,)
            )

            conn.commit()
            print("Product deleted successfully!")
        else:
            print("Deletion cancelled.")

    except ValueError:
        print("Please enter a valid product ID.")


def menu():
    while True:
        print("\n")
        print("=" * 50)
        print("       GROCERY STORE MANAGER")
        print("=" * 50)
        print("1. Add Product")
        print("2. View Products")
        print("3. Search Product")
        print("4. Update Stock")
        print("5. Sell Product")
        print("6. View Sales")
        print("7. Total Sales")
        print("8. Delete Product")
        print("9. Exit")
        print("=" * 50)

        choice = input("Enter your choice: ")

        if choice == "1":
            add_product()

        elif choice == "2":
            view_products()

        elif choice == "3":
            search_product()

        elif choice == "4":
            update_stock()

        elif choice == "5":
            sell_product()

        elif choice == "6":
            view_sales()

        elif choice == "7":
            total_sales()

        elif choice == "8":
            delete_product()

        elif choice == "9":
            print("Thank you for using Grocery Store Manager!")
            conn.close()
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    menu()