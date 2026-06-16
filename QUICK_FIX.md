# 🚀 QUICK FIX - Get Ollama Working NOW

## The Problem
Getting fallback responses instead of AI responses? **Timeout is too short!**

## The Fix (Already Applied ✅)
Timeout increased from 10s → 60s in `llama_chat.py`

## Test It Works

```bash
python test_llama_chat.py
```

**Should see:**
```
✅ Ollama connected successfully with llama3
✅ Got response from Ollama: Python is...
```

## If Still Not Working

### Quick Fix #1: Warm Up Ollama
```bash
ollama run llama3 "test"
```
Then start your Flask app.

### Quick Fix #2: Restart Everything
```bash
# Stop Ollama
Stop-Process -Name ollama -Force

# Start Ollama
ollama serve

# Start Flask
python app.py
```

### Quick Fix #3: Use Faster Model
```bash
ollama pull llama3:8b
```

Edit `llama_chat.py` line 19:
```python
self.model_name = "llama3:8b"
```

## Verify Ollama is Running

```bash
# Check process
Get-Process ollama

# Check models
ollama list

# Test directly
ollama run llama3 "what is 2+2?"
```

## Start Using

```bash
# 1. Warm up (optional but recommended)
ollama run llama3 "test"

# 2. Start app
python app.py

# 3. Open browser
http://localhost:5000

# 4. Login
student1 / password

# 5. Click chat button (bottom-left)

# 6. Send message and wait 10-30 seconds
```

## Expected Behavior

- **First message:** 10-30 seconds (model loading)
- **Next messages:** 2-10 seconds (model in memory)
- **Console shows:** ✅ Ollama connected, ✅ Got response
- **Chat shows:** AI-generated responses (not fallback)

## Still Having Issues?

Read: `TROUBLESHOOTING.md` for detailed solutions

## Quick Checklist

- [ ] Ollama installed
- [ ] Llama3 pulled (`ollama list`)
- [ ] Ollama running (`Get-Process ollama`)
- [ ] Test script passes (`python test_llama_chat.py`)
- [ ] Model pre-loaded (`ollama run llama3 "test"`)
- [ ] Flask app started (`python app.py`)
- [ ] Waited 10-30 seconds for first response

## That's It!

The fix is already applied. Just:
1. Pre-load model: `ollama run llama3 "test"`
2. Start app: `python app.py`
3. Chat and wait for first response

---

**TL;DR:** Timeout was 10s, now 60s. Pre-load model with `ollama run llama3 "test"` before starting Flask for best results.
