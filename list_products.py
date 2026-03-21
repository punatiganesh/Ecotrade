import sqlite3

def list_products():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    products = cursor.execute("SELECT id, name FROM products LIMIT 5").fetchall()
    for p in products:
        print(f"ID: {p['id']}, Name: {p['name']}")
    conn.close()

if __name__ == "__main__":
    list_products()
