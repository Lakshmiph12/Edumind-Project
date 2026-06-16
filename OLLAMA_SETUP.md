# Ollama + Llama3 Integration Setup

This guide will help you set up the chatbot integration with Ollama and Llama3.

## Prerequisites

1. **Install Ollama**
   - Windows: Download from https://ollama.ai/download
   - Run the installer and follow the instructions

2. **Pull Llama3 Model**
   ```bash
   ollama pull llama3
   ```

3. **Start Ollama Server**
   ```bash
   ollama serve
   ```
   
   Note: On Windows, Ollama usually starts automatically after installation.

## Testing the Integration

1. **Test Ollama Connection**
   ```bash
   python test_ollama.py
   ```
   
   This will verify that:
   - Ollama is running
   - Llama3 model is available
   - The API is responding correctly

2. **Start the EduMind Application**
   ```bash
   python app.py
   ```
   
   Or use the batch file:
   ```bash
   start_edumind.bat
   ```

3. **Test the Chatbot**
   - Log in to the application (http://localhost:5000)
   - Look for the chat widget in the bottom-left corner
   - Click the chat button to open the chat window
   - Type a message and press Enter or click Send

## How It Works

1. **User sends a message** → Frontend (JavaScript)
2. **Message sent to backend** → `/api/chat/send` endpoint
3. **Backend prefixes message** → "answer in short: {user_message}"
4. **Sent to Ollama** → `http://localhost:11434/api/generate`
5. **Ollama processes with Llama3** → Generates response
6. **Response returned** → Backend → Frontend → User sees it

## Configuration

### Change Ollama URL (if needed)
Edit `llama_chat.py`:
```python
self.ollama_url = "http://localhost:11434/api/generate"  # Change if Ollama runs elsewhere
```

### Change Model Name
Edit `llama_chat.py`:
```python
self.model_name = "llama3"  # Change to use a different model
```

### Change Prompt Prefix
Edit `llama_chat.py` in the `generate_response` method:
```python
prefixed_message = f"answer in short: {user_message}"  # Customize the prefix
```

## Troubleshooting

### Chat shows "Ollama not available" message
- Make sure Ollama is running: `ollama serve`
- Check if Llama3 is installed: `ollama list`
- Test connection: `python test_ollama.py`

### Slow responses
- Llama3 can be slow on CPU-only systems
- Consider using a smaller model: `ollama pull llama3:8b`
- Increase timeout in `llama_chat.py` if needed

### Connection refused
- Verify Ollama is running on port 11434
- Check firewall settings
- Try: `curl http://localhost:11434/api/generate`

### Model not found
- Pull the model: `ollama pull llama3`
- List available models: `ollama list`

## Fallback Behavior

If Ollama is not available, the chatbot will automatically fall back to rule-based responses. This ensures the application continues to work even if Ollama is down.

## Features

✅ Simple integration - just install Ollama and run
✅ Automatic fallback to rule-based responses
✅ "Answer in short" prefix for concise responses
✅ No filtering - direct pass-through to Ollama
✅ Chat history saved in database
✅ Works for all user roles (student, teacher, parent, admin)

## Example Usage

**User:** "What is Python?"
**Prefix added:** "answer in short: What is Python?"
**Ollama response:** "Python is a high-level programming language known for its simplicity and readability..."

The response is displayed directly in the chat widget without any modification.
