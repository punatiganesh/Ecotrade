import requests

base_url = "http://127.0.0.1:5000"

def test_chat():
    session1 = requests.Session()
    session2 = requests.Session()
    
    # 1. Register users
    session1.post(f"{base_url}/signup", data={"username": "user1", "email": "user1@example.com", "password": "password"})
    session2.post(f"{base_url}/signup", data={"username": "user2", "email": "user2@example.com", "password": "password"})
    
    # 2. Login users
    session1.post(f"{base_url}/login", data={"username": "user1", "password": "password"})
    session2.post(f"{base_url}/login", data={"username": "user2", "password": "password"})
    
    # 3. Create product with user1
    # Needs a db insert directly or via UI. Let's do it via DB for speed.
    import sqlite3
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO products (id, user_id, name, description, price, category, location, status) VALUES (1, 1, 'Product 1', 'Desc', 10, 'Electronics', 'Location', 'available')")
    conn.commit()
    conn.close()
    
    # 4. User2 starts chat about Product 1
    session2.get(f"{base_url}/start-chat/1")
    
    # 5. User2 sends message
    response = session2.post(
        f"{base_url}/send-message", 
        json={"conversation_id": 1, "message_text": "Hello world!"}
    )
    
    print("Status:", response.status_code)
    print("Content:", response.text)

if __name__ == "__main__":
    test_chat()
