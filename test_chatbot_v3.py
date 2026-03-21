import requests

def test_chatbot_v3():
    url = "http://127.0.0.1:5000/ai-chatbot"
    product_id = 33 # From list_products.py
    
    scenarios = [
        {"name": "Buying Intent", "data": {"question": "I want to buy a product"}},
        {"name": "Typo Handling", "data": {"question": "bokk"}},
        {"name": "Category Mention", "data": {"question": "books"}},
        {"name": "Condition (with ID)", "data": {"question": "What condition is it in?", "product_id": product_id}},
        {"name": "Why buy?", "data": {"question": "Why should I buy this?", "product_id": product_id}},
        {"name": "General Help", "data": {"question": "How does EcoTrade work?"}},
        {"name": "Suggestions", "data": {"question": "Suggest something"}}
    ]
    
    for s in scenarios:
        print(f"Testing Scenario: {s['name']}")
        response = requests.post(url, json=s['data'])
        print(f"User: {s['data']['question']}")
        print(f"Bot: {response.json().get('answer')}\n")

if __name__ == "__main__":
    test_chatbot_v3()
