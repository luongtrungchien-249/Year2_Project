document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const providerSelect = document.getElementById('provider-select');
    const urlGroup = document.getElementById('url-group');
    const keyGroup = document.getElementById('key-group');
    const baseUrlInput = document.getElementById('base-url');
    const modelNameInput = document.getElementById('model-name');
    const apiKeyInput = document.getElementById('api-key');
    const tempInput = document.getElementById('temperature');
    const maxTokensInput = document.getElementById('max-tokens');
    const saveConfigBtn = document.getElementById('save-config-btn');
    const toggleKeyBtn = document.getElementById('toggle-key');

    const chatContainer = document.getElementById('chat-container');
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const clearConsoleBtn = document.getElementById('clear-console-btn');
    const modeAgentBtn = document.getElementById('mode-agent');
    const modeChatBtn = document.getElementById('mode-chat');
    const agentStatusDot = document.getElementById('agent-status-dot');
    const headerStatusText = document.getElementById('header-status-text');

    let currentMode = 'agent'; // 'agent' or 'chat'
    let chatHistory = []; // stores recent history in [{role: 'user', content: '...'}, ...] format

    // Load Config from Server
    async function loadConfig() {
        try {
            const res = await fetch('/api/config');
            const data = await res.json();
            
            baseUrlInput.value = data.base_url || '';
            modelNameInput.value = data.model || '';
            apiKeyInput.value = data.api_key || '';
            tempInput.value = data.temperature !== undefined ? data.temperature : 0.7;
            maxTokensInput.value = data.max_tokens !== undefined ? data.max_tokens : 1500;
            
            // Set provider dropdown matching base_url
            if (data.base_url && data.base_url.includes('openai.com')) {
                providerSelect.value = 'openai';
            } else {
                providerSelect.value = 'local';
            }
            toggleProviderFields();
            updateStatusText(true, `Cấu hình đã tải: Model ${data.model}`);
        } catch (err) {
            console.error('Lỗi khi tải cấu hình:', err);
            updateStatusText(false, 'Lỗi kết nối tới Server API.');
        }
    }

    // Toggle Config Fields based on Provider
    function toggleProviderFields() {
        if (providerSelect.value === 'openai') {
            urlGroup.classList.add('hidden');
            keyGroup.classList.remove('hidden');
            if (!modelNameInput.value || modelNameInput.value.includes('qwen')) {
                modelNameInput.value = 'gpt-4o-mini';
            }
        } else {
            urlGroup.classList.remove('hidden');
            keyGroup.classList.add('hidden');
            if (modelNameInput.value.includes('gpt')) {
                modelNameInput.value = 'qwen2.5:7b';
            }
        }
    }

    providerSelect.addEventListener('change', toggleProviderFields);

    // Toggle API Key visibility
    toggleKeyBtn.addEventListener('click', () => {
        const type = apiKeyInput.getAttribute('type') === 'password' ? 'text' : 'password';
        apiKeyInput.setAttribute('type', type);
        toggleKeyBtn.classList.toggle('fa-eye');
        toggleKeyBtn.classList.toggle('fa-eye-slash');
    });

    // Save Config to Server
    saveConfigBtn.addEventListener('click', async () => {
        saveConfigBtn.disabled = true;
        saveConfigBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Đang lưu...';
        
        let urlVal = baseUrlInput.value.trim();
        if (providerSelect.value === 'openai') {
            urlVal = 'https://api.openai.com/v1'; // Default OpenAI endpoint
        }

        const payload = {
            api_key: apiKeyInput.value.trim(),
            base_url: urlVal,
            model: modelNameInput.value.trim(),
            temperature: parseFloat(tempInput.value),
            max_tokens: parseInt(maxTokensInput.value)
        };

        try {
            const res = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (data.status === 'success') {
                updateStatusText(true, `Đã cấu hình thành công: ${data.config.model}`);
                showToast('Đã lưu cấu hình!');
            }
        } catch (err) {
            console.error(err);
            showToast('Lỗi khi lưu cấu hình', 'error');
        } finally {
            saveConfigBtn.disabled = false;
            saveConfigBtn.innerHTML = '<i class="fa-solid fa-floppy-disk"></i> Lưu Cấu Hình';
        }
    });

    // Helper: update header status text
    function updateStatusText(active, text, state = 'normal') {
        headerStatusText.textContent = text;
        agentStatusDot.className = 'status-indicator';
        if (state === 'thinking') {
            agentStatusDot.classList.add('thinking');
        } else if (active) {
            agentStatusDot.classList.add('active');
        }
    }

    // Toast notifications
    function showToast(msg, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.style.position = 'fixed';
        toast.style.bottom = '20px';
        toast.style.right = '20px';
        toast.style.padding = '10px 20px';
        toast.style.borderRadius = '8px';
        toast.style.backgroundColor = type === 'success' ? '#10b981' : '#ef4444';
        toast.style.color = '#fff';
        toast.style.zIndex = '9999';
        toast.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
        toast.style.fontWeight = '600';
        toast.style.fontSize = '0.9rem';
        toast.textContent = msg;
        
        document.body.appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
    }

    // Toggle Execution Modes
    modeAgentBtn.addEventListener('click', () => {
        currentMode = 'agent';
        modeAgentBtn.classList.add('active');
        modeChatBtn.classList.remove('active');
        document.getElementById('header-title').textContent = 'Console Hoạt Động của Agent';
    });

    modeChatBtn.addEventListener('click', () => {
        currentMode = 'chat';
        modeChatBtn.classList.add('active');
        modeAgentBtn.classList.remove('active');
        document.getElementById('header-title').textContent = 'Chế độ Chat Thường (Không Tool)';
    });

    // Clear Console
    clearConsoleBtn.addEventListener('click', () => {
        chatContainer.innerHTML = '';
        chatHistory = [];
        showToast('Đã dọn sạch console!');
    });

    // Suggestion Buttons click handler
    document.querySelectorAll('.suggest-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            userInput.value = btn.getAttribute('data-query');
            userInput.focus();
        });
    });

    // Appending HTML templates for Agent states
    function appendUserMessage(text) {
        const bubble = document.createElement('div');
        bubble.className = 'chat-bubble user';
        bubble.innerHTML = `
            <div class="bubble-avatar"><i class="fa-solid fa-user"></i></div>
            <div class="bubble-content">${escapeHTML(text)}</div>
        `;
        chatContainer.appendChild(bubble);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    function appendAgentNode(type, title, content) {
        const node = document.createElement('div');
        node.className = `agent-node node-${type}`;
        
        let icon = 'fa-brain';
        if (type === 'action') icon = 'fa-screwdriver-wrench';
        if (type === 'observation') icon = 'fa-terminal';
        if (type === 'final') icon = 'fa-circle-check';

        node.innerHTML = `
            <div class="node-header">
                <i class="fa-solid ${icon}"></i> ${title}
            </div>
            <div class="node-body">${escapeHTML(content)}</div>
        `;
        chatContainer.appendChild(node);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        return node;
    }

    function appendChatResponsePlaceholder() {
        const bubble = document.createElement('div');
        bubble.className = 'chat-bubble assistant';
        bubble.innerHTML = `
            <div class="bubble-avatar"><i class="fa-solid fa-robot"></i></div>
            <div class="bubble-content"><i class="fa-solid fa-circle-notch fa-spin"></i> Đang suy nghĩ...</div>
        `;
        chatContainer.appendChild(bubble);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        return bubble;
    }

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

    // Submit Chat form handler
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const query = userInput.value.trim();
        if (!query) return;

        appendUserMessage(query);
        userInput.value = '';

        if (currentMode === 'chat') {
            await handleDirectChat(query);
        } else {
            await handleAgentRun(query);
        }
    });

    // Direct Chat Flow
    async function handleDirectChat(query) {
        const placeholder = appendChatResponsePlaceholder();
        const contentDiv = placeholder.querySelector('.bubble-content');
        updateStatusText(true, 'Đang gửi yêu cầu...', 'thinking');

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: query,
                    history: chatHistory
                })
            });
            const data = await response.json();
            if (data.error) {
                contentDiv.style.color = '#ef4444';
                contentDiv.textContent = `Lỗi: ${data.error}`;
            } else {
                contentDiv.textContent = data.content;
                chatHistory.push({ role: 'user', content: query });
                chatHistory.push({ role: 'assistant', content: data.content });
                if (chatHistory.length > 8) chatHistory.splice(0, 2);
            }
        } catch (err) {
            contentDiv.style.color = '#ef4444';
            contentDiv.textContent = 'Lỗi hệ thống không thể kết nối tới mô hình.';
        } finally {
            updateStatusText(true, 'Hoạt động bình thường');
        }
    }

    // Agent ReAct Execution Flow (Streaming SSE via fetch)
    async function handleAgentRun(query) {
        updateStatusText(true, 'Agent đang phân tích...', 'thinking');
        
        try {
            const response = await fetch('/api/agent/run', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: query,
                    history: chatHistory
                })
            });

            if (!response.ok) {
                const errData = await response.json();
                appendAgentNode('final', 'Lỗi Hệ Thống', errData.error || 'Lỗi không xác định.');
                updateStatusText(true, 'Hoạt động bình thường');
                return;
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = '';
            let finalAnswerText = '';

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop(); // save trailing partial line

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const rawData = line.slice(6);
                        try {
                            const step = JSON.parse(rawData);
                            processAgentStep(step);
                            if (step.type === 'final_answer') {
                                finalAnswerText = step.content;
                            }
                        } catch (e) {
                            console.error('Lỗi parse JSON event:', e);
                        }
                    }
                }
            }

            if (finalAnswerText) {
                chatHistory.push({ role: 'user', content: query });
                chatHistory.push({ role: 'assistant', content: finalAnswerText });
                if (chatHistory.length > 8) chatHistory.splice(0, 2);
            }

        } catch (err) {
            console.error('Lỗi khi chạy Agent stream:', err);
            appendAgentNode('final', 'Lỗi Hệ Thống', 'Đường truyền dữ liệu Server-Sent Events bị gián đoạn.');
        } finally {
            updateStatusText(true, 'Hoạt động bình thường');
        }
    }

    // Process a single ReAct step yielded from backend
    function processAgentStep(step) {
        if (step.type === 'thought') {
            updateStatusText(true, 'Agent đang suy nghĩ...', 'thinking');
            appendAgentNode('thought', `Thought (Bước ${step.iteration})`, step.content);
        } else if (step.type === 'action') {
            updateStatusText(true, `Đang chạy tool: ${step.tool}...`, 'thinking');
            appendAgentNode('action', `Action: Gọi công cụ [${step.tool}]`, `Tool: ${step.tool}\nĐối số (Argument): ${step.argument}`);
        } else if (step.type === 'observation') {
            updateStatusText(true, 'Nhận phản hồi từ công cụ...', 'thinking');
            appendAgentNode('observation', 'Observation (Kết quả)', step.content);
        } else if (step.type === 'final_answer') {
            updateStatusText(true, 'Đã tìm ra câu trả lời!', 'normal');
            appendAgentNode('final', 'Final Answer (Kết quả cuối cùng)', step.content);
        }
    }

    // Initialize Page
    loadConfig();
});
