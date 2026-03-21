import requests

def test_chatbot():
    url = "http://127.0.0.1:5000/ai-chatbot"
    product_id = 33 # From list_products.py
    
    # Test case 1: General inquiry
    print("Testing Case 1: General inquiry")
    response = requests.post(url, json={"question": "What is this product?", "product_id": product_id})
    print(response.json())
    
    # Test case 2: Condition inquiry
    print("\nTesting Case 2: Condition inquiry")
    response = requests.post(url, json={"question": "What is the condition of this item?", "product_id": product_id})
    print(response.json())

    # Test case 3: Utility inquiry
    print("\nTesting Case 3: Utility inquiry")
    response = requests.post(url, json={"question": "Why should I buy this product?", "product_id": product_id})
    print(response.json())
    
    # Test case 4: Eco inquiry
    print("\nTesting Case 4: Eco inquiry")
    response = requests.post(url, json={"question": "Is this product eco-friendly?", "product_id": product_id})
    print(response.json())

if __name__ == "__main__":
    test_chatbot()
