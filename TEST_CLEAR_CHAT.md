# Testing Clear Chat Feature

## Issue Fixed
The clear chat function has been improved with better error handling and debugging.

## What Was Fixed

1. **Added console logging** - See what's happening in browser console (F12)
2. **Added error handling** - Better error messages
3. **Added fallback** - Uses alert() if showToast() doesn't work
4. **Added credentials** - Ensures session cookies are sent
5. **Added validation** - Checks if elements exist before using them

## How to Test

### Step 1: Start the Application
```bash
python app.py
```

### Step 2: Open Browser
Navigate to: http://localhost:5000

### Step 3: Login
Use any demo account:
- student1 / password
- teacher1 / password

### Step 4: Open Browser Console
Press **F12** to open Developer Tools
Go to **Console** tab

### Step 5: Open Chat Widget
Click the chat button (bottom-left corner)

### Step 6: Send Some Messages
Send 2-3 test messages to create chat history

### Step 7: Click Clear Button
Click the trash icon (🗑️) in the chat header

### Step 8: Watch Console Output
You should see:
```
clearChat() called
User confirmed, proceeding with clear...
Sending clear request to server...
Server response status: 200
Server response data: {success: true, deleted_count: X}
Successfully cleared X messages
```

### Step 9: Verify Results
- Chat messages should be cleared
- Welcome message should appear
- Success toast/alert should show
- Console should show no errors

## Expected Behavior

### Success Case
1. Confirmation dialog appears
2. User clicks OK
3. Loading spinner shows
4. Messages are cleared from database
5. UI resets to welcome message
6. Success notification shows: "✅ Chat cleared! (X messages removed)"

### Error Cases

**If not logged in:**
- Server returns 401
- Error message shows
- Original messages restored

**If network error:**
- Catch block executes
- Error message shows
- Original messages restored

**If element not found:**
- Alert shows: "Error: Chat messages container not found"
- Function exits safely

## Debugging

### Check Console for Errors
Open browser console (F12) and look for:
- Red error messages
- Failed network requests
- JavaScript errors

### Check Network Tab
1. Open Developer Tools (F12)
2. Go to Network tab
3. Click clear button
4. Look for POST request to `/api/chat/clear`
5. Check status code (should be 200)
6. Check response (should have success: true)

### Check Server Logs
Look at Flask console output for:
```
POST /api/chat/clear
200 OK
```

Or errors like:
```
Error clearing chat history: ...
```

## Common Issues

### Issue: Nothing happens when clicking clear button
**Solution:**
1. Check browser console for errors
2. Verify clearChat function exists: Type `clearChat` in console
3. Check if button has onclick="clearChat()"

### Issue: Confirmation dialog doesn't appear
**Solution:**
1. Check if browser is blocking popups
2. Try in different browser
3. Check console for JavaScript errors

### Issue: Server returns 401 (Not logged in)
**Solution:**
1. Make sure you're logged in
2. Check if session cookie exists
3. Try logging out and back in

### Issue: Server returns 500 (Server error)
**Solution:**
1. Check Flask console for error details
2. Check database connection
3. Verify ChatMessage model exists

### Issue: Messages not cleared from database
**Solution:**
1. Check if messages exist: Query ChatMessage table
2. Verify user_id and session_id match
3. Check database permissions

## Manual API Test

You can test the API directly using curl:

```bash
# First, login to get session cookie
curl -c cookies.txt -X POST http://localhost:5000/login \
  -d "username=student1&password=password"

# Then clear chat
curl -b cookies.txt -X POST http://localhost:5000/api/chat/clear \
  -H "Content-Type: application/json"
```

Expected response:
```json
{
  "success": true,
  "message": "Cleared 5 messages",
  "deleted_count": 5
}
```

## Verification Checklist

- [ ] Button appears in chat header
- [ ] Button has trash icon (🗑️)
- [ ] Clicking shows confirmation dialog
- [ ] Confirming shows loading spinner
- [ ] Console shows "clearChat() called"
- [ ] Console shows "Sending clear request to server..."
- [ ] Console shows "Server response status: 200"
- [ ] Console shows "Successfully cleared X messages"
- [ ] Messages disappear from UI
- [ ] Welcome message appears
- [ ] Success notification shows
- [ ] No errors in console
- [ ] Can send new messages after clear

## Success!

If all steps work, the clear chat feature is functioning correctly!

## Still Not Working?

If it's still not working after following this guide:

1. **Check the console output** - Look for specific error messages
2. **Try the manual API test** - See if backend is working
3. **Clear browser cache** - Ctrl+Shift+Delete
4. **Try incognito mode** - Rule out cache issues
5. **Restart Flask app** - Ensure latest code is loaded
6. **Check file changes** - Verify clearChat function exists in main.js

## Quick Fix

If nothing else works, try this quick fix:

1. Open browser console (F12)
2. Paste this code and press Enter:

```javascript
function clearChat() {
    if (!confirm('Clear chat?')) return;
    fetch('/api/chat/clear', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        credentials: 'same-origin'
    })
    .then(r => r.json())
    .then(d => {
        if (d.success) {
            document.getElementById('chatMessages').innerHTML = 
                '<div class="chat-message bot-message"><div class="message-content">' +
                '<i class="fas fa-robot me-2"></i>Hello! I\'m EduMind AI, your learning assistant. How can I help you today?' +
                '</div></div>';
            alert('Chat cleared! (' + d.deleted_count + ' messages)');
        } else {
            alert('Failed to clear chat');
        }
    })
    .catch(e => alert('Error: ' + e));
}
```

3. Now click the clear button again

This will temporarily override the function for testing.
