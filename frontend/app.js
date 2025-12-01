const API_URL = "http://localhost:8000"; // Address of your Python backend

const chatContainer = document.getElementById('chat-container');
const userInput = document.getElementById('user-input');
const statusIndicator = document.getElementById('connection-status');

// 1. Check Backend Connection on Load
async function checkHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (response.ok) {
            statusIndicator.innerHTML = '<span class="w-2 h-2 bg-green-500 rounded-full"></span> System Online';
        }
    } catch (error) {
        statusIndicator.innerHTML = '<span class="w-2 h-2 bg-red-500 rounded-full"></span> Backend Offline (Run main.py)';
    }
}
checkHealth();

// 2. Add Message to UI
function addMessage(text, isUser) {
    const div = document.createElement('div');
    div.className = `flex gap-4 ${isUser ? 'flex-row-reverse' : ''}`;
    
    const avatar = isUser 
        ? `<div class="w-8 h-8 rounded-full bg-gray-600 flex-shrink-0 flex items-center justify-center text-white text-xs"><i class="fas fa-user"></i></div>`
        : `<div class="w-8 h-8 rounded-full bg-[#2F5233] flex-shrink-0 flex items-center justify-center text-white text-xs">AI</div>`;

    const bubbleClass = isUser 
        ? 'bg-green-700 text-white rounded-tr-none' 
        : 'bg-white border border-gray-200 text-gray-800 rounded-tl-none';

    // Parse Markdown for AI
    const content = isUser ? text : marked.parse(text);

    div.innerHTML = `
        ${avatar}
        <div class="${bubbleClass} p-4 rounded-2xl shadow-sm text-sm leading-relaxed max-w-[85%] overflow-hidden">
            <div class="prose prose-sm max-w-none ${isUser ? 'text-white' : 'text-gray-800'}">
                ${content}
            </div>
        </div>
    `;
    chatContainer.appendChild(div);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// 3. Send Logic
async function sendMessage() {
    const query = userInput.value.trim();
    if (!query) return;

    // UI Updates
    userInput.value = '';
    userInput.style.height = 'auto';
    addMessage(query, true);

    // Loading State
    const loadingId = 'loading-' + Date.now();
    addMessage('<div id="' + loadingId + '"><i class="fas fa-spinner fa-spin"></i> Thinking...</div>', false);

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();
        
        // Remove loading
        document.getElementById(loadingId).parentElement.parentElement.remove();
        
        // Show Answer
        addMessage(data.answer, false);

    } catch (error) {
        document.getElementById(loadingId).parentElement.parentElement.remove();
        addMessage("⚠️ Error connecting to server. Is `main.py` running?", false);
        console.error(error);
    }
}

// Auto-resize & Enter key
userInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
});

userInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});