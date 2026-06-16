# Troubleshooting Guide - Ollama Chatbot

## Issue: Getting Fallback Responses Instead of AI Responses

### Symptoms
- Chat widget shows rule-based responses
- Not getting AI-generated answers from Llama3
- Responses like "I'm here to help! I can assist with..."

### Solution

The most common cause is **timeout issues**. Ollama needs time to:
1. Load the model (first request: 10-30 seconds)
2. Generate responses (subsequent requests: 2-10 seconds)

### Fix Applied ✅

The code has been updated with:
- **60-second timeout** for model loading
- **60-second timeout** for response generation
- Debug logging to see what's happening

### Verify It's Working

Run this test:
```bash
python test_llama_chat.py
```

**Expected output:**
```
✅ Ollama connected successfully with llama3
✅ Got response from Ollama: Python is a high-level...
```

**If you see:**
```
⚠️ Ollama not available: ...timeout...
```

Then Ollama is taking too long. Try these solutions:

## Solutions for Timeout Issues

### Solution 1: Warm Up Ollama
Run this command first to load the model:
```bash
ollama run llama3 "test"
```

This pre-loads the model into memory. Then start your Flask app.

### Solution 2: Use a Smaller Model
If llama3 is too slow:
```bash
ollama pull llama3:8b
```

Then edit `llama_chat.py`:
```python
self.model_name = "llama3:8b"  # Smaller, faster model
```

### Solution 3: Increase Timeout Further
Edit `llama_chat.py` if you have a slow system:
```python
timeout=120  # 2 minutes
```

### Solution 4: Keep Ollama Warm
Create a script to ping Ollama every 5 minutes:

**keep_warm.py:**
```python
import requests
import time

while True:
    try:
        requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3", "prompt": "test", "stream": False},
            timeout=60
        )
        print("✅ Ollama is warm")
    except:
        print("⚠️ Ollama not responding")
    time.sleep(300)  # Wait 5 minutes
```

Run in background:
```bash
python keep_warm.py
```

## Other Common Issues

### Issue: "Connection Refused"

**Cause:** Ollama is not running

**Solution:**
```bash
ollama serve
```

Or check if it's running:
```bash
Get-Process ollama
```

### Issue: "Model Not Found"

**Cause:** Llama3 not installed

**Solution:**
```bash
ollama pull llama3
ollama list  # Verify it's there
```

### Issue: Empty Responses

**Cause:** Model returned empty string

**Solution:**
1. Check Ollama logs
2. Try a different model
3. Restart Ollama:
```bash
# Kill Ollama
Stop-Process -Name ollama -Force

# Start again
ollama serve
```

### Issue: Very Slow Responses (>60 seconds)

**Cause:** CPU-only processing, large model

**Solutions:**
1. Use smaller model: `ollama pull llama3:8b`
2. Use GPU if available
3. Increase system RAM
4. Close other applications

## Debugging Steps

### Step 1: Test Ollama Directly
```bash
ollama run llama3 "what is 2+2?"
```

Should respond quickly with "4".

### Step 2: Test Python API
```bash
python test_direct.py
```

Should show:
```
✅ Success!
Response: Python is a high-level programming language...
```

### Step 3: Test llama_chat Module
```bash
python test_llama_chat.py
```

Should show:
```
✅ Ollama connected successfully
✅ Got response from Ollama
```

### Step 4: Test in Flask App
1. Start app: `python app.py`
2. Watch console output
3. Login and send chat message
4. Look for these messages:
   - `🔄 Checking Ollama connection...`
   - `✅ Ollama connected successfully`
   - `📤 Sending to Ollama`
   - `✅ Got response from Ollama`

If you see `❌` or `⚠️`, there's an issue.

## Performance Tips

### Tip 1: Pre-load Model
Before starting Flask:
```bash
ollama run llama3 "hello"
```

### Tip 2: Keep Model in Memory
Ollama keeps models in memory for ~5 minutes after last use. Send periodic requests to keep it warm.

### Tip 3: Use Faster Model
```bash
ollama pull mistral  # Smaller, faster alternative
```

Edit `llama_chat.py`:
```python
self.model_name = "mistral"
```

### Tip 4: Optimize System
- Close unnecessary applications
- Ensure 8GB+ RAM available
- Use SSD for faster model loading

## Checking Logs

### Flask Console
Watch for these messages:
```
✅ Ollama connected successfully with llama3
📤 Sending to Ollama: answer in short: ...
📥 Ollama response status: 200
✅ Got response from Ollama: ...
```

### Browser Console (F12)
Check for JavaScript errors:
```javascript
// Should see successful API calls
POST /api/chat/send 200 OK
```

### Ollama Logs
Check Ollama service logs for errors.

## Still Not Working?

### Checklist
- [ ] Ollama is installed
- [ ] Ollama is running (`Get-Process ollama`)
- [ ] Llama3 is installed (`ollama list`)
- [ ] Port 11434 is not blocked
- [ ] `test_direct.py` works
- [ ] `test_llama_chat.py` works
- [ ] Timeout is at least 60 seconds
- [ ] Model is pre-loaded (`ollama run llama3 "test"`)

### Get More Info
Add this to `llama_chat.py` at the top:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

This will show detailed debug information.

### Last Resort
1. Restart Ollama:
```bash
Stop-Process -Name ollama -Force
ollama serve
```

2. Restart Flask app

3. Clear browser cache (Ctrl+Shift+Delete)

4. Try in incognito/private window

## Success Indicators

You'll know it's working when:
- ✅ Test scripts pass
- ✅ Console shows "✅ Ollama connected"
- ✅ Console shows "✅ Got response from Ollama"
- ✅ Chat shows AI-generated responses (not fallback)
- ✅ Responses are contextual and varied
- ✅ First response takes 10-30 seconds
- ✅ Subsequent responses take 2-10 seconds

## Summary

The main issue was **timeout too short**. The fix:
- Increased timeout from 10s to 60s
- Added debug logging
- Added user-friendly waiting message

If you're still having issues after following this guide, the problem is likely:
1. Ollama not running
2. Model not loaded
3. System too slow (need smaller model)
4. Port blocked by firewall

Run the test scripts to diagnose!
