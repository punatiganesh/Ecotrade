# 💬 Chat & Messaging - Quick Test Guide

## 🚀 Test Chat in 5 Minutes

### Setup: You Already Have Test Accounts!

```
sellers:
  - seller1 / pass123
  - seller2 / pass123

buyers:
  - buyer1 / pass123
  - buyer2 / pass123
```

---

## 📋 Test Case 1: Send First Message

**Browser 1 (Buyer):**

1. Start Flask app: `python app.py`
2. Login as: `buyer1 / pass123`
3. Go to: Buy Items
4. Find product from seller1
5. Click: "View Details"
6. Click: "Chat with seller1" button

**Verify:**

- ✅ Chat page opens
- ✅ Shows: "Chat with seller1"
- ✅ Shows: Product name
- ✅ Empty message history
- ✅ Text input box visible

---

## 💬 Test Case 2: Exchange Messages

**Browser 1 (Buyer1):**

1. In chat window, type: `"Hi, is this still available?"`
2. Click: "Send" button
3. **Verify:**
   - ✅ Message appears in **BLUE** (right side)
   - ✅ Shows timestamp
   - ✅ Text input clears

**Browser 2 (Seller1) - NEW SESSION:**

1. Open new browser or incognito window
2. Login as: `seller1 / pass123`
3. Go directly to: `http://localhost:5000/chat/5` (if product ID is 5)
4. **Verify:**
   - ✅ Buyer1's message appears in **GREY** (left side)
   - ✅ Shows timestamp
   - ✅ Shows sender name: "buyer1"

**Browser 2 (Seller1):**

1. Type: `"Yes! Available. Can do ₹180"`
2. Click: Send
3. **Verify:**
   - ✅ Message appears in BLUE (right side) for seller1
   - ✅ Timestamp shown

**Browser 1 (Buyer1) - SWITCH BACK:**

1. Refresh page: `F5`
2. **Verify:**
   - ✅ Seller1's reply appears in GREY (left)
   - ✅ Full conversation history visible
   - ✅ Both messages in order

---

## 🔔 Test Case 3: Notifications

**Prerequisites:**

- Buyer1 and Seller1 already chatted
- Have 2 browser windows/tabs open

**Browser 1 (Buyer1):**

1. Navigate away from chat
2. Go to: Home page or Buy Items
3. Look at: Notification bell (top navbar)

**Browser 2 (Seller1):**

1. Still on chat page: `/chat/5`
2. Type message: `"Can you pick up today?"`
3. Click: Send

**Browser 1 (Buyer1) - OBSERVE:**

1. Notification bell shows: Red badge with number
2. Click bell
3. **Verify:**
   - ✅ Dropdown shows recent notifications
   - ✅ See: "New Message from seller1 about [product]"
   - ✅ Click notification → Jumps to chat

---

## 🔄 Test Case 4: Message Persistence

**Goal:** Verify messages save to database (not lost on refresh)

**Browser 1 (Buyer1):**

1. In chat, send: `"I'll take it! Meet at 5 PM"`
2. Wait 2 seconds
3. Refresh page: `F5`
4. **Verify:**
   - ✅ Message still there
   - ✅ All previous messages visible
   - ✅ Order is preserved

---

## 🔐 Test Case 5: Security - Login Required

**Browser 1 (LOGGED OUT):**

1. Logout from any account
2. Try to visit: `http://localhost:5000/chat/5`
3. **Verify:**
   - ✅ Redirected to login page
   - ✅ Flash message: "Please log in first"

**Browser 1 (LOGGED IN):**

1. Login as: `buyer1 / pass123`
2. Visit: `http://localhost:5000/chat/5`
3. **Verify:**
   - ✅ Can access chat

---

## 🎭 Test Case 6: Different Products = Different Chats

**Setup:**

- Have 2 products from same seller
- Product A (ID: 5), Product B (ID: 6)

**Browser 1 (Buyer1):**

1. Chat about Product A: `/chat/5`
2. Send: `"Message about product A"`
3. Navigate to Product B: `/chat/6`
4. Send: `"Message about product B"`

**Verify:**

- ✅ Product A chat has only message 1
- ✅ Product B chat has only message 2
- ✅ Messages don't mix

---

## ➡️ Test Case 7: Bidirectional Flow

**Goal:** Verify message can go both ways

**Session 1 (Buyer1):** `→ Seller1`

1. Send: `"Can you do ₹150?"`

**Session 2 (Seller1):** `← Buyer1` receives message

1. Refresh to see message
2. Send reply: `"My lowest is ₹170"`

**Session 1 (Buyer1):** `← Seller1` receives message

1. Refresh to see message
2. Send: `"Deal! ₹170"`

**Session 2 (Seller1):** `← Buyer1` receives message

1. Send: `"Great! Let's meet"`

**Verify at each step:**

- ✅ Message appears on correct side (blue=sender, grey=receiver)
- ✅ Message persists after refresh
- ✅ Conversation flows naturally

---

## 📱 Test Case 8: Message Format

**Browser 1 (Buyer1):**

Test different message types:

1. **Multi-line message:**

   ```
   Hi,
   Is this available?
   Can deliver?
   ```

   ✅ Enter multiple lines with Enter key
   ✅ Message sends as multi-line
   ✅ Displays correctly

2. **Special characters:**
   - Send: `Price: ₹150-200?!`
   - ✅ Displays correctly

3. **Numbers & URLs:**
   - Send: `Call me: 9876543210`
   - ✅ Displays correctly (note: links not clickable)

4. **Empty message:**
   - Send: (empty)
   - ✅ Should not send or show error

---

## 🆘 Test Case 9: Error Handling

**Test 1 - Invalid Product:**

1. Try: `http://localhost:5000/chat/9999`
2. **Verify:**
   - ✅ Shows error or redirects
   - ✅ Flash message: "Product not found"

**Test 2 - Blank Message:**

1. Open chat
2. Click Send without typing
3. **Verify:**
   - ✅ Message doesn't send
   - ✅ No error on UI (silently fails)

---

## 📊 Database Verification

**Check messages were saved:**

```bash
# From command line, check database
sqlite3 database.db "SELECT COUNT(*) as message_count FROM messages;"

# Should show number of messages sent
# Example output: message_count
#                 12
```

---

## ✅ Complete Chat Test Checklist

After running all tests, verify:

- [ ] Messages send successfully
- [ ] Messages appear immediately for sender
- [ ] Messages persist after page refresh
- [ ] Other user can see messages
- [ ] Messages appear on correct side (blue/grey)
- [ ] Timestamps display correctly
- [ ] Notifications work correctly
- [ ] Chat requires login
- [ ] Different products have separate chats
- [ ] Multi-line messages work
- [ ] Special characters display correctly
- [ ] Cannot access without login
- [ ] Product not found shows error
- [ ] Conversation flows both directions
- [ ] Message history is preserved

**Score:** All ✅ = **Chat Feature WORKING!** 🎉

---

## 🐛 If Tests Fail

### "Chat page doesn't load"

```
Fix:
1. Verify you're logged in
2. Check product ID exists
3. Check browser console (F12) for errors
4. Reload Flask app
```

### "Message won't send"

```
Fix:
1. Check message is not empty
2. Check for JavaScript errors (F12)
3. Verify product_id in URL
4. Check network tab for POST errors
```

### "Can't see other person's message"

```
Fix:
1. Refresh page (F5)
2. Check you're chatting on same product
3. Have other person send message first
4. Check receiver_id is correct
```

### "Notification doesn't appear"

```
Fix:
1. Refresh browser
2. Check notification bell location (top right)
3. Have message sender logged into different account
4. Check database has notification
```

---

## 🚀 Next Steps

After successful testing:

1. ✅ Verify all test cases pass
2. ✅ Try with more messages
3. ✅ Test with multiple products
4. ✅ Test with different user pairs

Then move on to testing other features!

---

**Happy chatting! 💬**

Last Updated: March 10, 2026
