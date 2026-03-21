# 💬 EcoTrade Chat & Messaging System

## Buyer-Seller Real-Time Communication

---

## ✅ Feature Overview

The chat system allows **buyers and sellers to communicate directly about products**:

- 💬 Real-time chat interface
- 📱 Per-product conversations
- 🔔 Notifications when receiving messages
- 💬 Message history
- ⏰ Timestamps on all messages
- 🔒 Secure (requires login)

---

## 🗄️ Database Structure

**Messages Table:**

```sql
CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    message_text TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users (id),
    FOREIGN KEY (receiver_id) REFERENCES users (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);
```

---

## 🚀 How to Access Chat

### Method 1: From Product Details Page

```
1. Click "Buy Items" or view a product
2. Click "View Details" on any product card
3. On product details page, look for "Chat" button
4. Click "Chat with [seller_name]"
5. ✅ Opens chat interface
```

### Method 2: From URL

```
Direct URL: /chat/<product_id>
Example: http://localhost:5000/chat/5
```

### Method 3: Via Product Details

```
- Every product page has a "Contact Seller" or "Chat" button
- Click it to start chatting with the seller
```

---

## 💬 Chat Interface

### Layout

```
┌─────────────────────────────────────────┐
│ Chat with [seller_username]             │ Header
│ Product: [Product Name]    [Back]       │
├─────────────────────────────────────────┤
│                                         │
│  Your Message (blue, right-aligned)    │ Your messages
│
│  Their Message (grey, left-aligned)    │ Their messages
│                                         │
├─────────────────────────────────────────┤
│ [Type message...] [Send Button]         │ Input area
├─────────────────────────────────────────┤
│ [View Product] [Back to Home]           │ Quick actions
└─────────────────────────────────────────┘
```

---

## 📝 Sending a Message

**Step-by-step:**

1. **Locate the message input field**
   - At bottom of chat window
   - Textarea with placeholder "Type your message..."

2. **Type your message**
   - Share details, ask questions, negotiate price
   - Multi-line support

3. **Click "Send" button**
   - Button: "📎 Send" (paper plane icon)
   - Or press Submit

4. **Message appears immediately**
   - Your messages: Blue, right-aligned
   - Received timestamp
   - Notification sent to other user

---

## 🔔 Notifications for Messages

**When you receive a message:**

1. Notification bell shows new badge
2. Title: "New Message"
3. Message: "New message from [username] about the product"
4. Click notification → Opens chat

**How to check:**

```
1. Look at notification bell (top navbar)
2. Red badge shows unread count
3. Click bell → See message notification
4. Click notification → Opens the specific chat
```

---

## 💡 Use Cases

### Scenario 1: Buyer Asking Questions

```
Buyer: "Is this book in mint condition?"
Seller: "Yes, used only once. No markings."
Buyer: "Can you do ₹180 instead of ₹200?"
Seller: "₹190 is my lowest. Deal?"
Buyer: "Okay, I'll take it!"
```

### Scenario 2: Seller Confirming Details

```
Seller: "Hi, is this still available?"
Buyer: "Yes, still available"
Seller: "Can we meet at Central Park?"
Buyer: "I'll be there at 3 PM tomorrow"
```

### Scenario 3: Order Details

```
Buyer: "Do you deliver?"
Seller: "Free delivery in Mumbai"
Buyer: "Great! Placing order now"
```

---

## 🔄 Message Flow

```
User A (Buyer) types message
    ↓
Click "Send" button
    ↓
HTTP POST to /send-message
    ↓
Message inserted into database
    ↓
Notification created for User B (Seller)
    ↓
Message appears in User A's chat (blue, right)
    ↓
User B sees message (grey, left)
    ↓
User B can reply
    ↓
Cycle repeats
```

---

## 🔒 Security Features

✅ **Login Required**

- Cannot chat without login
- All chats linked to your account

✅ **Per-Product Isolation**

- Each product has separate conversations
- No message leakage between products

✅ **Bidirectional Filtering**

- Only see messages for this product
- Only between participants

✅ **Data Validation**

- All inputs sanitized
- SQL injection protected
- XSS protection

---

## 📱 API Routes

### Get Chat Messages

```
Route: GET /chat/<product_id>
Auth: Required (login)
Parameters: product_id (URL)
Response: Renders chat.html with messages
```

**Example:**

```
GET /chat/5
→ Shows all messages between logged-in user and product 5 seller
```

### Send Message

```
Route: POST /send-message
Auth: Required (login)
Content-Type: application/json
Body: {
  "product_id": 5,
  "receiver_id": 2,
  "message_text": "Your message here"
}
Response: JSON {success, message}
```

**Example Request:**

```bash
curl -X POST http://localhost:5000/send-message \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 5,
    "receiver_id": 2,
    "message_text": "Is this still available?"
  }'
```

**Response:**

```json
{
  "success": true,
  "message": {
    "sender": "buyer1",
    "text": "Is this still available?",
    "timestamp": "2026-03-10 14:30:45",
    "is_own": true
  }
}
```

---

## 🧪 Testing Chat Feature

### Test Case 1: Start Chat

```
1. Login as buyer1
2. Go to Buy Items
3. Find product from seller1
4. Click "Chat with seller1"
5. ✅ Chat window opens with product name
```

### Test Case 2: Send Message

```
1. In chat window, type: "Is this available?"
2. Click Send
3. ✅ Message appears in blue (right side)
4. ✅ Shows timestamp
```

### Test Case 3: Receive Message

```
1. Seller1 logs in (different browser/account)
2. Goes to /chat/5 (same product)
3. ✅ Sees buyer1's message in grey (left side)
4. Types reply: "Yes, available"
5. Clicks Send
6. Switch back to buyer1
7. ✅ Sees seller1's message in grey (left)
```

### Test Case 4: Message History

```
1. Chat with someone about a product
2. Send 3-4 messages
3. Refresh page
4. ✅ All messages still there (persistent)
```

### Test Case 5: Notifications

```
1. Login as buyer1
2. Go to chat with seller1
3. Have seller1 send a message (in another session)
4. Switch back to buyer1 browser/tab
5. ✅ Notification bell shows "1" badge
6. ✅ Dropdown shows "New Message" notification
7. Click notification → Opens chat
```

---

## 📊 Viewing Your Chats

**Currently, EcoTrade doesn't have a "Messages" inbox page**, but you can access chats:

### Option 1: From Products

1. Go to "My Orders" or "Seller Orders"
2. Click product → Navigate to chat via product page

### Option 2: Direct URL

- Know the product_id? Go to: `/chat/{product_id}`

### Option 3: Notifications

- Notification bell → Click message notification → Opens chat

---

## 💬 Message Format & Limitations

**What You Can Send:**

- ✅ Plain text
- ✅ Multiple lines
- ✅ Numbers & special characters
- ✅ Emojis (in most browsers)

**What You Cannot Send:**

- ❌ No HTML/links
- ❌ No file uploads
- ❌ No images in messages

**Message Length:**

- No explicit limit but keep reasonable (~5000 chars)

---

## 🔍 Finding Your Conversations

**Quick Tips:**

1. **Search by Product:**
   - Remember product ID? Go to `/chat/5`

2. **From Notifications:**
   - Notification bell shows recent messages
   - Click to jump to chat

3. **From Product Pages:**
   - Every product detail page links to chat
   - Click "Chat with [seller]"

4. **From Orders:**
   - My Orders → Click product → Chat button

---

## ⚠️ Important Notes

1. **One conversation per product**
   - Seller & Buyer: Only one chat thread per product
   - Different products = Different chats

2. **Messages are permanent**
   - Once sent, cannot delete
   - Stored in database

3. **Timestamps are UTC**
   - Messages show server timestamp
   - Format: YYYY-MM-DD HH:MM:SS

4. **Real-time updates**
   - Messages don't auto-refresh
   - Refresh browser to see new messages
   - Or click notification to jump to chat

5. **Chat is separate from orders**
   - You can chat before/after buying
   - Chat doesn't create orders
   - Chat doesn't indicate purchase status

---

## 🚀 Future Enhancements

Possible improvements (not yet implemented):

- [ ] Messages inbox/history page
- [ ] Real-time message refresh (WebSockets)
- [ ] Message reactions/emojis
- [ ] File/image sharing
- [ ] Message search
- [ ] Block/report user
- [ ] Read receipts
- [ ] Typing indicators

---

## 📋 Quick Reference

| Feature          | Status   | Location       |
| ---------------- | -------- | -------------- |
| Send messages    | ✅ Ready | Chat page      |
| Receive messages | ✅ Ready | Chat page      |
| View history     | ✅ Ready | Chat page      |
| Notifications    | ✅ Ready | Bell icon      |
| Per-product      | ✅ Ready | /chat/<id>     |
| Security         | ✅ Ready | Login required |

---

## 🆘 Troubleshooting

**Problem: "Chat not working"**

- ✅ Solution: Make sure you're logged in
- ✅ Solution: Verify product_id is correct
- ✅ Solution: Check browser console for errors

**Problem: "Message didn't send"**

- ✅ Solution: Check if message is empty
- ✅ Solution: Verify product exists
- ✅ Solution: Try again

**Problem: "Can't see other person's messages"**

- ✅ Solution: Refresh page
- ✅ Solution: Both users should chat about same product
- ✅ Solution: Verify receiver_id is correct

**Problem: "No notification received"**

- ✅ Solution: Check notification bell
- ✅ Solution: Refresh browser
- ✅ Solution: Check if notification system is working

---

## 🎓 Example Workflow

### Complete Chat Session

```
STEP 1: Buyer finds product
  - URL: http://localhost:5000/buy-items
  - Sees: "Used Math Book" by seller1

STEP 2: Buyer clicks "View Details"
  - URL: http://localhost:5000/product/5
  - Sees: Full product details
  - Clicks: "Chat with seller1" button

STEP 3: Buyer sends first message
  - URL: http://localhost:5000/chat/5
  - Sees: Empty chat with seller1
  - Types: "Hi, is this book available?"
  - Clicks: Send
  - Message appears in blue (right side)
  - Seller notification created

STEP 4: Seller sees notification
  - URL: http://localhost:5000 (any page)
  - Sees: Bell icon with "1" badge
  - Clicks: Bell
  - Sees: "New Message from buyer1 about Used Math Book"
  - Clicks: Notification
  - Opens: /chat/5

STEP 5: Seller responds
  - Types: "Yes! Available. ₹200 or best offer?"
  - Clicks: Send
  - Message appears in grey (left side)
  - Buyer notification created

STEP 6: Buyer sees reply
  - Notification bell shows message
  - Can negotiate price
  - Eventually decides to buy
  - Proceeds to checkout

STEP 7: Chat concludes
  - Chat history preserved
  - Both can review conversation
  - Order created separately
```

---

## ✨ Summary

**EcoTrade Chat System:**

- ✅ Direct buyer-seller communication
- ✅ Per-product conversations
- ✅ Real-time notifications
- ✅ Secure & persistent
- ✅ Easy to use interface

**To start chatting:**

1. Login
2. Find a product
3. Click "Chat"
4. Type message
5. Send

**Questions? Comments?** Use the chat system! 💬

---

Last Updated: March 10, 2026
