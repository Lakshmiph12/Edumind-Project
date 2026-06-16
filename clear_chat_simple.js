/**
 * SIMPLE CLEAR CHAT IMPLEMENTATION
 * Copy this entire file content and paste at the END of static/js/main.js
 */

// Simple, working clear chat function
window.clearChatHistory = function() {
    console.log('🗑️ Clear chat initiated');
    
    // Confirm with user
    if (!confirm('Are you sure you want to clear all chat messages?')) {
        console.log('❌ User cancelled');
        return;
    }
    
    console.log('✅ User confirmed, clearing...');
    
    // Get chat messages container
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) {
        console.error('❌ Chat messages container not found!');
        alert('Error: Cannot find chat messages');
        return;
    }
    
    // Save original content in case of error
    const originalHTML = chatMessages.innerHTML;
    
    // Show loading
    chatMessages.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-2">Clearing chat...</p>
        </div>
    `;
    
    console.log('📤 Sending DELETE request to server...');
    
    // Call backend API
    fetch('/api/chat/clear', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        credentials: 'same-origin'
    })
    .then(response => {
        console.log('📥 Response status:', response.status);
        
        if (!response.ok) {
            throw new Error('Server returned ' + response.status);
        }
        
        return response.json();
    })
    .then(data => {
        console.log('📥 Response data:', data);
        
        if (data.success) {
            // SUCCESS - Clear UI and show welcome message
            console.log('✅ Success! Cleared', data.deleted_count, 'messages');
            
            chatMessages.innerHTML = `
                <div class="chat-message bot-message">
                    <div class="message-content">
                        <i class="fas fa-robot me-2"></i>
                        Hello! I'm EduMind AI, your learning assistant. How can I help you today?
                    </div>
                </div>
            `;
            
            // Reset flag
            window.chatHistoryLoaded = false;
            
            // Show success message
            alert('✅ Chat cleared! Removed ' + data.deleted_count + ' messages.');
            
        } else {
            // FAILURE - Restore original
            console.error('❌ Server returned success=false');
            chatMessages.innerHTML = originalHTML;
            alert('❌ Failed to clear chat: ' + (data.error || 'Unknown error'));
        }
    })
    .catch(error => {
        // ERROR - Restore original
        console.error('❌ Error:', error);
        chatMessages.innerHTML = originalHTML;
        alert('❌ Error clearing chat: ' + error.message);
    });
};

// Override any existing clearChat function
window.clearChat = window.clearChatHistory;

console.log('✅ Clear chat function loaded. Test with: clearChat()');
