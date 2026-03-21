import sqlite3

def inspect_db():
    conn = sqlite3.connect('c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db')
    cursor = conn.cursor()
    
    table_name = 'product_images'
    print(f"Schema for {table_name}:")
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  Col ID: {col[0]}, Name: {col[1]}, Type: {col[2]}")
            
    conn.close()



if __name__ == "__main__":
    inspect_db()
