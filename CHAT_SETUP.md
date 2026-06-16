# Chat Feature Setup Guide

## Overview
The EduMind AI chat feature uses LLaMA3 for intelligent responses. If LLaMA3 is not available locally, the system automatically falls back to rule-based responses.

## Features
- ✅ Floating chat icon (bottom-left corner)
- ✅ Available to all user roles (student, teacher, parent, admin)
- ✅ Disabled during test sessions for students
- ✅ Conversation history
- ✅ Automatic fallback if LLaMA3 is unavailable

## LLaMA3 Setup (Optional)

### Option 1: Using Hugging Face Model
If you have LLaMA3 model downloaded via Hugging Face:

1. The system will automatically look for models in:
   - `~/.cache/huggingface/hub/models--meta-llama--Meta-Llama-3-8B`
   - `./models/llama3`
   - Or use model ID: `meta-llama/Meta-Llama-3-8B-Instruct`

2. Install required packages:
   ```bash
   pip install transformers torch accelerate
   ```

### Option 2: Using Fallback (Default)
If LLaMA3 is not available, the system uses intelligent rule-based responses that can:
- Answer questions about Arithmetic Progression, Geometric Progression, and Trigonometry
- Provide platform guidance
- Help with navigation
- Offer study tips

## Usage

1. **Access Chat**: Click the chat icon at the bottom-left corner
2. **Send Messages**: Type your question and press Enter or click Send
3. **View History**: Previous conversations are automatically loaded
4. **Test Sessions**: Chat is automatically disabled for students during assessment sessions

## Configuration

The chat feature works out of the box. No additional configuration needed!

If you want to use LLaMA3:
1. Ensure the model is available locally
2. Install transformers and torch
3. The system will automatically detect and use it

## Troubleshooting

- **Chat not appearing**: Make sure you're logged in
- **Model not loading**: Check console for errors. System will use fallback automatically
- **Chat disabled**: If you're a student, check if you're in an active test session

