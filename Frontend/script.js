// API Base URL
const API_BASE = 'http://127.0.0.1:8000';

// Global App State
let currentUser = null;
let activeChatUser = null;
let allUsers = [];
let pollingInterval = null;
let editingMessageId = null;
let typingTimeout = null;

// Initialize Page-Specific Logic on Load
document.addEventListener('DOMContentLoaded', () => {
    // 1. Check Auth State
    checkAuth();

    // 2. Register Form Handler
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }

    // 3. Login Form Handler
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }

    // 4. Dashboard Setup
    if (document.body.classList.contains('dashboard-body')) {
        initDashboard();
    }
});

// --- AUTH UTILS ---
function checkAuth() {
    currentUser = JSON.parse(localStorage.getItem('currentUser'));
    const path = window.location.pathname;
    const isAuthPage = path.includes('login.html') || path.includes('register.html') || path.includes('index.html') || path === '/' || path === '';

    if (!currentUser && !isAuthPage) {
        // Redirect to login if not logged in and trying to access dashboard
        window.location.href = 'login.html';
    } else if (currentUser && (path.includes('login.html') || path.includes('register.html'))) {
        // Redirect to dashboard if logged in and trying to access login/register
        window.location.href = 'dashboard.html';
    }
}

// --- USER REGISTRATION ---
async function handleRegister(e) {
    e.preventDefault();
    const errorAlert = document.getElementById('error-alert');
    errorAlert.classList.add('d-none');

    const full_name = document.getElementById('full_name').value.trim();
    const username = document.getElementById('username').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value.trim();
    const profile_image = document.getElementById('profile_image').value;

    try {
        const response = await fetch(`${API_BASE}/users/register/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ full_name, username, email, password, profile_image })
        });

        const data = await response.json();

        if (response.ok) {
            showToast('Account created successfully! Redirecting to login...', 'success');
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 1500);
        } else {
            showErrorAlert(data.error || 'Registration failed.');
        }
    } catch (err) {
        showErrorAlert('Could not connect to backend server.');
    }
}

// --- USER LOGIN ---
async function handleLogin(e) {
    e.preventDefault();
    const errorAlert = document.getElementById('error-alert');
    errorAlert.classList.add('d-none');

    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value.trim();

    try {
        const response = await fetch(`${API_BASE}/users/login/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (response.ok) {
            localStorage.setItem('currentUser', JSON.stringify(data));
            showToast('Sign in successful! Entering dashboard...', 'success');
            setTimeout(() => {
                window.location.href = 'dashboard.html';
            }, 1000);
        } else {
            showErrorAlert(data.error || 'Invalid credentials.');
        }
    } catch (err) {
        showErrorAlert('Could not connect to backend server.');
    }
}

// --- DASHBOARD INITIALIZATION ---
function initDashboard() {
    if (!currentUser) return;

    // Load Logged-In User Details in UI
    document.getElementById('current-user-name').textContent = currentUser.full_name;
    document.getElementById('current-user-username').textContent = `@${currentUser.username}`;
    document.getElementById('current-user-avatar').src = currentUser.profile_image;

    // Setup Logout Event
    document.getElementById('logout-btn').addEventListener('click', handleLogout);

    // Load User list immediately, then set up polling interval (every 3 seconds)
    loadUsers();
    pollingInterval = setInterval(() => {
        loadUsers(true); // silent refresh
        if (activeChatUser) {
            loadChatHistory(activeChatUser.username, true);
        }
    }, 3000);

    // Search Box Listener (Bonus Feature)
    const searchInput = document.getElementById('user-search');
    searchInput.addEventListener('input', () => {
        filterAndRenderUserList(searchInput.value.trim());
    });

    // Chat Form Send Event
    const chatForm = document.getElementById('chat-form');
    chatForm.addEventListener('submit', sendMessage);

    // Emoji Picker Trigger (Bonus Feature)
    const emojiBtn = document.getElementById('emoji-picker-btn');
    const emojiDrawer = document.getElementById('emoji-drawer');
    emojiBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        emojiDrawer.classList.toggle('d-none');
    });

    // Click outside to close emoji drawer
    document.addEventListener('click', () => {
        emojiDrawer.classList.add('d-none');
    });

    // Add emoji clicks
    document.querySelectorAll('.emoji-item').forEach(emoji => {
        emoji.addEventListener('click', (e) => {
            e.stopPropagation();
            const messageInput = document.getElementById('message-input');
            messageInput.value += emoji.textContent;
            messageInput.focus();
            emojiDrawer.classList.add('d-none');
        });
    });

    // Typing Status Keypress Event (Bonus Feature)
    const messageInput = document.getElementById('message-input');
    messageInput.addEventListener('input', handleTypingHeartbeat);

    // Edit message update & cancel buttons
    document.getElementById('update-btn').addEventListener('click', saveMessageEdit);
    document.getElementById('cancel-edit-btn').addEventListener('click', cancelMessageEdit);
}

// --- LOGOUT OPERATION ---
async function handleLogout() {
    if (!currentUser) return;
    clearInterval(pollingInterval);

    try {
        await fetch(`${API_BASE}/users/logout/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: currentUser.username })
        });
    } catch (err) {
        console.error('Logout error on server:', err);
    }

    localStorage.removeItem('currentUser');
    window.location.href = 'login.html';
}

// --- LOAD USERS LIST ---
async function loadUsers(silent = false) {
    try {
        const response = await fetch(`${API_BASE}/users/`);
        if (response.ok) {
            const data = await response.json();
            // Exclude logged in user from list
            allUsers = data.filter(u => u.username !== currentUser.username);
            const searchQuery = document.getElementById('user-search').value.trim();
            filterAndRenderUserList(searchQuery);
        }
    } catch (err) {
        if (!silent) {
            console.error('Failed to load users', err);
            document.getElementById('users-list-container').innerHTML = 
                `<div class="empty-users"><i class="fa-solid fa-triangle-exclamation"></i> Server connection failed.</div>`;
        }
    }
}

// --- FILTER & RENDER USERS ---
function filterAndRenderUserList(query = '') {
    const container = document.getElementById('users-list-container');
    const filtered = allUsers.filter(u => 
        u.full_name.toLowerCase().includes(query.toLowerCase()) || 
        u.username.toLowerCase().includes(query.toLowerCase())
    );

    if (filtered.length === 0) {
        container.innerHTML = `<div class="empty-users">No users found.</div>`;
        return;
    }

    // Build the user list DOM
    let html = '';
    filtered.forEach(user => {
        const isActive = activeChatUser && activeChatUser.username === user.username;
        const statusClass = user.is_online ? 'online-dot' : 'offline-dot';
        
        // Show Typing Status if applicable
        const isTyping = user.is_typing_to === currentUser.username;
        const textPreview = isTyping 
            ? `<span class="user-item-typing">typing...</span>` 
            : `<span class="user-item-lastmsg">Click to view chat history</span>`;

        html += `
            <div class="user-item ${isActive ? 'active' : ''}" onclick="selectUserToChat('${user.username}')">
                <div class="user-avatar-wrapper">
                    <img src="${user.profile_image}" alt="${user.full_name}">
                    <span class="${statusClass}"></span>
                </div>
                <div class="user-item-info">
                    <div class="user-item-name-row">
                        <h4>${user.full_name}</h4>
                    </div>
                    ${textPreview}
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

// --- SELECT USER TO CHAT ---
function selectUserToChat(username) {
    const selected = allUsers.find(u => u.username === username);
    if (!selected) return;

    activeChatUser = selected;
    editingMessageId = null;
    cancelMessageEdit(); // Reset input state if they were editing a message elsewhere

    // Open Container
    document.getElementById('empty-chat-placeholder').classList.add('d-none');
    document.getElementById('active-chat-container').classList.remove('d-none');

    // Set header info
    document.getElementById('active-chat-avatar').src = selected.profile_image;
    document.getElementById('active-chat-name').textContent = selected.full_name;
    
    // Status text
    updateActiveUserHeaderStatus(selected);

    // Load conversation history immediately
    loadChatHistory(username);

    // Highlight user item in sidebar
    const searchInput = document.getElementById('user-search');
    filterAndRenderUserList(searchInput.value.trim());
}

// Update Active Header details
function updateActiveUserHeaderStatus(user) {
    const statusEl = document.getElementById('active-chat-status');
    if (user.is_online) {
        statusEl.className = 'status-online';
        statusEl.innerHTML = `<i class="fa-solid fa-circle"></i> Active Now`;
    } else {
        statusEl.className = 'status-offline';
        statusEl.innerHTML = `<i class="fa-solid fa-circle"></i> Offline`;
    }
}

// --- CONVERSATION HISTORY ---
async function loadChatHistory(username, silent = false) {
    try {
        const response = await fetch(`${API_BASE}/conversation/${username}/?current_user=${currentUser.username}`);
        if (response.ok) {
            const messages = await response.json();
            renderMessages(messages);
            
            // Check typing status of this specific active user
            // Find latest active user data in allUsers state (which is polled)
            const updatedUser = allUsers.find(u => u.username === username);
            if (updatedUser) {
                updateActiveUserHeaderStatus(updatedUser);
                const typingIndicator = document.getElementById('typing-indicator');
                const typingText = document.getElementById('typing-text');
                
                if (updatedUser.is_typing_to === currentUser.username) {
                    typingText.textContent = `${updatedUser.full_name} is typing`;
                    typingIndicator.classList.remove('d-none');
                } else {
                    typingIndicator.classList.add('d-none');
                }
            }
        }
    } catch (err) {
        console.error('Failed to load chat history', err);
    }
}

// --- RENDER CHAT MESSAGES ---
function renderMessages(messages) {
    const container = document.getElementById('message-log-container');
    const wasAtBottom = container.scrollHeight - container.clientHeight <= container.scrollTop + 100;
    
    let html = '';
    messages.forEach(msg => {
        const isMe = msg.sender === currentUser.username;
        const msgClass = isMe ? 'sent' : 'received';
        
        // Render actions block only for own messages (Edit/Delete CRUD)
        const actionsHtml = isMe ? `
            <div class="message-actions">
                <button class="btn-msg-action" onclick="startMessageEdit(${msg.chat_id}, '${msg.message.replace(/'/g, "\\'")}')" title="Edit Message">
                    <i class="fa-solid fa-pen"></i>
                </button>
                <button class="btn-msg-action btn-msg-delete" onclick="deleteMessage(${msg.chat_id})" title="Delete Message">
                    <i class="fa-solid fa-trash"></i>
                </button>
            </div>
        ` : '';

        html += `
            <div class="message-bubble-wrapper ${msgClass}" id="chat-msg-${msg.chat_id}">
                <div class="message-bubble-row ${msgClass}">
                    <div class="message-text-bubble">
                        <p>${escapeHTML(msg.message)}</p>
                    </div>
                    ${actionsHtml}
                </div>
                <div class="message-info">
                    <span class="msg-time-stamp">${msg.sent_at.split(' ')[1] || msg.sent_at}</span>
                </div>
            </div>
        `;
    });

    container.innerHTML = html;

    // Scroll to bottom if we were already near bottom or it is the first load
    if (wasAtBottom || container.dataset.firstLoad !== 'true') {
        container.scrollTop = container.scrollHeight;
        container.dataset.firstLoad = 'true';
    }
}

// --- SEND MESSAGE ---
async function sendMessage(e) {
    e.preventDefault();
    if (!activeChatUser) return;

    const input = document.getElementById('message-input');
    const message = input.value.trim();
    if (!message) return;

    // Reset typing status immediately
    clearTimeout(typingTimeout);
    sendTypingIndicator(false);

    try {
        const response = await fetch(`${API_BASE}/chats/send/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                sender: currentUser.username,
                receiver: activeChatUser.username,
                message: message
            })
        });

        if (response.ok) {
            input.value = '';
            loadChatHistory(activeChatUser.username);
        }
    } catch (err) {
        showToast('Message send failed. Check connection.', 'error');
    }
}

// --- START EDIT MESSAGE (CRUD - UPDATE) ---
function startMessageEdit(chatId, currentMsgText) {
    editingMessageId = chatId;
    
    // Populate form
    const input = document.getElementById('message-input');
    input.value = currentMsgText;
    input.focus();

    // Toggle actions buttons
    document.getElementById('send-btn').classList.add('d-none');
    document.getElementById('update-btn').classList.remove('d-none');
    document.getElementById('cancel-edit-btn').classList.remove('d-none');
}

// Save Edit
async function saveMessageEdit() {
    if (!editingMessageId) return;

    const input = document.getElementById('message-input');
    const message = input.value.trim();
    if (!message) return;

    try {
        const response = await fetch(`${API_BASE}/chats/update/${editingMessageId}/`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });

        if (response.ok) {
            showToast('Message updated successfully', 'success');
            cancelMessageEdit();
            loadChatHistory(activeChatUser.username);
        } else {
            showToast('Failed to update message', 'error');
        }
    } catch (err) {
        showToast('Connection error updating message', 'error');
    }
}

// Cancel Edit
function cancelMessageEdit() {
    editingMessageId = null;
    document.getElementById('message-input').value = '';
    
    // Toggle action buttons back
    document.getElementById('send-btn').classList.remove('d-none');
    document.getElementById('update-btn').classList.add('d-none');
    document.getElementById('cancel-edit-btn').classList.add('d-none');
}

// --- DELETE MESSAGE (CRUD - DELETE) ---
async function deleteMessage(chatId) {
    if (!confirm('Are you sure you want to delete this message? This action is permanent.')) return;

    try {
        const response = await fetch(`${API_BASE}/chats/delete/${chatId}/`, {
            method: 'DELETE'
        });

        if (response.ok) {
            showToast('Message deleted', 'success');
            if (editingMessageId === chatId) {
                cancelMessageEdit();
            }
            loadChatHistory(activeChatUser.username);
        } else {
            showToast('Failed to delete message', 'error');
        }
    } catch (err) {
        showToast('Connection error deleting message', 'error');
    }
}

// --- TYPING HEARTBEAT HANDLER (Bonus Feature) ---
function handleTypingHeartbeat() {
    if (!activeChatUser) return;
    
    // Send active typing indicator
    sendTypingIndicator(true);

    // Reset timeout to clear typing state after 2 seconds of inactivity
    clearTimeout(typingTimeout);
    typingTimeout = setTimeout(() => {
        sendTypingIndicator(false);
    }, 2000);
}

async function sendTypingIndicator(isTyping) {
    try {
        await fetch(`${API_BASE}/chats/typing/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: currentUser.username,
                typing_to: isTyping ? activeChatUser.username : null
            })
        });
    } catch (err) {
        console.error('Typing status heartbeat failed', err);
    }
}

// --- ALERTS & NOTIFICATIONS ---
function showErrorAlert(message) {
    const errorAlert = document.getElementById('error-alert');
    if (errorAlert) {
        errorAlert.querySelector('.alert-message').textContent = message;
        errorAlert.classList.remove('d-none');
    }
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    if (!toast) return;

    toast.textContent = message;
    toast.style.borderLeftColor = type === 'success' ? 'var(--success)' : 'var(--danger)';
    toast.classList.remove('d-none');

    setTimeout(() => {
        toast.classList.add('d-none');
    }, 3000);
}

// --- ESCAPE HTML UTILITY ---
function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
        tag => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            "'": '&#39;',
            '"': '&quot;'
        }[tag] || tag)
    );
}
