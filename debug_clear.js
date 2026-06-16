// Simple debug script - paste this in browser console to test

console.log('=== DEBUGGING CLEAR CHAT ===');

// Test 1: Check if button exists
const clearButton = document.querySelector('button[onclick="clearChat()"]');
console.log('Clear button found:', clearButton);

// Test 2: Check if clearChat function exists
console.log('clearChat function exists:', typeof clearChat);

// Test 3: Try calling the API directly
console.log('Testing API call...');
fetch('/api/chat/clear', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    credentials: 'same-origin'
})
.then(r => {
    console.log('Response status:', r.status);
    return r.json();
})
.then(d => {
    console.log('Response data:', d);
})
.catch(e => {
    console.error('Error:', e);
});
