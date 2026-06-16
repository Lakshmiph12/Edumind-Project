"""
LLaMA3 Chat Integration for EduMind AI
Handles chat interactions using Ollama with Llama3
"""

import os
import logging
import requests

logger = logging.getLogger(__name__)

class LLaMAChat:
    """
    Wrapper for LLaMA3 model via Ollama to handle chat interactions
    """
    
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.model_name = "llama3"
        self.model_loaded = False
        
    def load_model(self):
        """
        Check if Ollama is available
        """
        if self.model_loaded:
            return True
        
        try:
            # Test Ollama connection with a simple request
            # Use longer timeout for first request (model loading)
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model_name,
                    "prompt": "test",
                    "stream": False
                },
                timeout=60  # Increased timeout for model loading
            )
            
            if response.status_code == 200:
                self.model_loaded = True
                logger.info(f"Ollama connection successful with model: {self.model_name}")
                print(f"✅ Ollama connected successfully with {self.model_name}")
                return True
            else:
                logger.warning(f"Ollama returned status {response.status_code}. Using fallback responses.")
                print(f"⚠️ Ollama returned status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            logger.warning(f"Ollama not available: {e}. Using fallback responses.")
            print(f"⚠️ Ollama not available: {e}")
            return False
    
    def generate_response(self, user_message, conversation_history=None, user_context=None):
        """
        Generate AI response to user message using Ollama
        
        Args:
            user_message: The user's message
            conversation_history: List of previous messages in format [{"role": "user/assistant", "content": "..."}]
            user_context: Dict with user info (role, name, current_subject, etc.)
        
        Returns:
            AI response string
        """
        if not self.model_loaded:
            # Try to load/check Ollama
            print("🔄 Checking Ollama connection...")
            if not self.load_model():
                # Fallback to rule-based responses
                print("❌ Ollama not available, using fallback")
                return self._fallback_response(user_message, user_context, conversation_history)
        
        try:
            # Prefix the user message with "answer in short"
            prefixed_message = f"answer in short: {user_message}"
            
            print(f"📤 Sending to Ollama: {prefixed_message[:50]}...")
            
            # Send request to Ollama
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model_name,
                    "prompt": prefixed_message,
                    "stream": False
                },
                timeout=60  # Increased timeout for response generation
            )
            
            print(f"📥 Ollama response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result.get('response', '').strip()
                
                print(f"✅ Got response from Ollama: {ai_response[:100]}...")
                
                if ai_response:
                    return ai_response
                else:
                    logger.warning("Empty response from Ollama")
                    print("⚠️ Empty response from Ollama")
                    return self._fallback_response(user_message, user_context, conversation_history)
            else:
                logger.error(f"Ollama returned status {response.status_code}")
                print(f"❌ Ollama error status: {response.status_code}")
                print(f"Response text: {response.text[:200]}")
                return self._fallback_response(user_message, user_context, conversation_history)
            
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            print("⏱️ Ollama request timed out")
            return "I'm taking a bit longer to think. Please try asking again."
        except Exception as e:
            logger.error(f"Error generating Ollama response: {e}")
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return self._fallback_response(user_message, user_context, conversation_history)
    

    
    def _fallback_response(self, user_message, user_context, conversation_history=None):
        """
        Fallback rule-based responses when LLaMA3 is not available
        """
        message_lower = user_message.lower()
        
        # Check conversation history for context
        if conversation_history:
            # Look at recent messages for context
            recent_context = " ".join([msg.get("content", "") for msg in conversation_history[-4:]])
            message_lower = (message_lower + " " + recent_context.lower())
        
        # Educational topic responses
        if any(word in message_lower for word in ['arithmetic', 'progression', 'ap']):
            return "Arithmetic Progression (AP) is a sequence where each term after the first is obtained by adding a constant difference. The nth term is given by: an = a + (n-1)d, where 'a' is the first term and 'd' is the common difference. Would you like help with a specific AP problem?"
        
        if any(word in message_lower for word in ['geometric', 'progression', 'gp']):
            return "Geometric Progression (GP) is a sequence where each term after the first is obtained by multiplying the previous term by a constant ratio. The nth term is: an = a × r^(n-1), where 'a' is the first term and 'r' is the common ratio. How can I help you with GP?"
        
        if any(word in message_lower for word in ['trigonometry', 'trig', 'sin', 'cos', 'tan']):
            return "Trigonometry deals with relationships between angles and sides of triangles. Key concepts include sine (sin), cosine (cos), and tangent (tan) ratios. The Pythagorean identity is: sin²θ + cos²θ = 1. What specific trigonometric concept would you like to explore?"
        
        # General help
        if any(word in message_lower for word in ['help', 'how', 'what', 'explain']):
            return "I'm here to help! I can assist with:\n• Explaining mathematical concepts (AP, GP, Trigonometry)\n• Guiding you through the platform\n• Answering questions about your progress\n• Providing study tips\n\nWhat would you like to know?"
        
        if any(word in message_lower for word in ['hello', 'hi', 'hey']):
            return f"Hello! I'm EduMind AI, your learning assistant. How can I help you today?"
        
        if any(word in message_lower for word in ['practice', 'question', 'problem']):
            return "To practice questions, navigate to Subjects → Select a topic → Click 'Practice' or 'Start'. The system will adapt questions to your level. Would you like help finding a specific topic?"
        
        if any(word in message_lower for word in ['progress', 'mastery', 'dashboard']):
            return "You can view your progress on the Dashboard. It shows your mastery levels, concepts learned, and recent activity. The system uses Bayesian Knowledge Tracing to track your understanding. Would you like to know more about any specific metric?"
        
        # Default response
        return "I understand you're asking about: " + user_message + ". I'm here to help with educational topics, platform navigation, and learning guidance. Could you provide more details about what you'd like to know?"

# Global instance
llama_chat = LLaMAChat()

