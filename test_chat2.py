import requests
import sqlite3

base_url = "http://127.0.0.1:5000"

def test_chat():
    session1 = requests.Session()
    session2 = requests.Session()
    
    # Register/Login
    session1.post(f"{base_url}/signup", data={"username": "user10", "email": "user10@example.com", "password": "password"})
    session2.post(f"{base_url}/signup", data={"username": "user20", "email": "user20@example.com", "password": "password"})
    
    session1.post(f"{base_url}/login", data={"username": "user10", "password": "password"})
    session2.post(f"{base_url}/login", data={"username": "user20", "password": "password"})
    
    # Create product
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    # Find user10 id
    cursor.execute("SELECT id FROM users WHERE username='user10'")
    u1_id = cursor.fetchone()[0]
    cursor.execute("INSERT INTO products (user_id, name, description, price, category, location, status) VALUES (?, 'Product 10', 'Desc', 10, 'Electronics', 'Location', 'available')", (u1_id,))
    conn.commit()
    p_id = cursor.lastrowid
    conn.close()
    
    # start chat
    response = session2.get(f"{base_url}/start-chat/{p_id}", allow_redirects=False)
    print("Redirect from start-chat:", response.headers.get("Location"))
    if not response.headers.get("Location"):
        print("start-chat returned:", response.text)
        return
        
    conv_id = int(response.headers.get("Location").split("/")[-1])
    print("Conversation ID:", conv_id)
    
    # send message
    response = session2.post(
        f"{base_url}/send-message", 
        json={"conversation_id": conv_id, "message_text": "Hello world!"}
    )
    
    print("Send Message Status:", response.status_code)
    try:
        print("Send Message JSON:", response.json())
    except:
        print("Send Message Content:", response.text)

if __name__ == "__main__":
    test_chat()
