document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const sidebar = document.getElementById("sidebar");
  const sidebarCloseBtn = document.getElementById("sidebar-close-btn");
  const sidebarOpenBtn = document.getElementById("sidebar-open-btn");
  const newChatBtn = document.getElementById("new-chat-btn");
  const historyList = document.getElementById("history-list");
  
  const scrollArea = document.getElementById("scroll-area");
  const welcomeHero = document.getElementById("welcome-hero");
  const messagesStream = document.getElementById("messages-stream");
  
  const chatForm = document.getElementById("chat-form");
  const promptTextarea = document.getElementById("prompt-textarea");
  const sendButton = document.getElementById("send-button");
  const tokensCounter = document.getElementById("tokens-counter");
  const headerModelName = document.getElementById("header-model-name");
  const currentModelBadge = document.getElementById("current-model-badge");
  
  // Settings Modal Elements
  const settingsModal = document.getElementById("settings-modal");
  const settingsOpenBtn = document.getElementById("settings-open-btn");
  const modelSelectTrigger = document.getElementById("model-select-trigger");
  const settingsCloseBtn = document.getElementById("settings-close-btn");
  const modalCancelBtn = document.getElementById("modal-cancel-btn");
  const settingsForm = document.getElementById("settings-form");
  
  const modalModelSelect = document.getElementById("modal-model-select");
  const modalApiKey = document.getElementById("modal-api-key");
  const modalBaseUrl = document.getElementById("modal-base-url");
  const modalTemp = document.getElementById("modal-temp");
  const modalTempVal = document.getElementById("modal-temp-val");
  
  const promptCards = document.querySelectorAll(".prompt-card");

  let conversationHistory = [];
  let isGenerating = false;
  let currentTotalTokens = 0;

  // --- Sidebar Toggle Handling ---
  sidebarCloseBtn.addEventListener("click", () => {
    sidebar.classList.add("collapsed");
    sidebarOpenBtn.classList.add("visible");
  });

  sidebarOpenBtn.addEventListener("click", () => {
    sidebar.classList.remove("collapsed");
    sidebarOpenBtn.classList.remove("visible");
  });

  // --- Modal Open / Close ---
  function openSettings() {
    settingsModal.classList.add("active");
  }

  function closeSettings() {
    settingsModal.classList.remove("active");
  }

  settingsOpenBtn.addEventListener("click", openSettings);
  modelSelectTrigger.addEventListener("click", openSettings);
  settingsCloseBtn.addEventListener("click", closeSettings);
  modalCancelBtn.addEventListener("click", closeSettings);

  modalTemp.addEventListener("input", (e) => {
    modalTempVal.textContent = e.target.value;
  });

  // --- Load Config ---
  async function loadConfig() {
    try {
      const res = await fetch("/api/v1/config");
      if (res.ok) {
        const data = await res.json();
        modalModelSelect.value = data.model || "gpt-4o-mini";
        modalApiKey.value = data.api_key || "";
        modalBaseUrl.value = data.base_url || "";
        modalTemp.value = data.temperature ?? 0.7;
        modalTempVal.textContent = data.temperature ?? 0.7;
        
        updateModelUI(data.model || "gpt-4o-mini");
      }
    } catch (err) {
      console.error("Lỗi khi tải cấu hình:", err);
    }
  }

  function updateModelUI(modelName) {
    let displayName = "Agent 4o Mini";
    if (modelName === "mock") displayName = "Mock Simulator (Offline)";
    else if (modelName.includes("gpt-4o")) displayName = "OpenAI " + modelName;
    else if (modelName.includes("qwen") || modelName.includes("llama")) displayName = "Ollama " + modelName;
    else displayName = modelName;

    headerModelName.textContent = displayName;
    currentModelBadge.textContent = modelName;
  }

  // --- Save Config ---
  settingsForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      model: modalModelSelect.value,
      api_key: modalApiKey.value.trim(),
      base_url: modalBaseUrl.value.trim() || null,
      temperature: parseFloat(modalTemp.value),
      max_tokens: 2000
    };

    try {
      const res = await fetch("/api/v1/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        updateModelUI(payload.model);
        closeSettings();
      }
    } catch (err) {
      alert("Lỗi khi lưu cấu hình: " + err.message);
    }
  });

  // --- New Chat Reset ---
  newChatBtn.addEventListener("click", () => {
    if (isGenerating) return;
    conversationHistory = [];
    currentTotalTokens = 0;
    tokensCounter.textContent = "0";
    messagesStream.innerHTML = "";
    welcomeHero.classList.remove("hidden");
    promptTextarea.value = "";
    updateSendButtonState();
    promptTextarea.focus();
  });

  // --- Prompt Suggestions Cards ---
  promptCards.forEach(card => {
    card.addEventListener("click", () => {
      const prompt = card.getAttribute("data-prompt");
      if (prompt) {
        promptTextarea.value = prompt;
        updateSendButtonState();
        handleSendMessage();
      }
    });
  });

  // --- Auto Resize Textarea & Button State ---
  promptTextarea.addEventListener("input", () => {
    promptTextarea.style.height = "auto";
    promptTextarea.style.height = Math.min(promptTextarea.scrollHeight, 180) + "px";
    updateSendButtonState();
  });

  promptTextarea.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  });

  function updateSendButtonState() {
    const hasText = promptTextarea.value.trim().length > 0;
    sendButton.disabled = !hasText || isGenerating;
  }

  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    handleSendMessage();
  });

  // --- Main Message Sender & SSE Stream Reader ---
  async function handleSendMessage() {
    const query = promptTextarea.value.trim();
    if (!query || isGenerating) return;

    isGenerating = true;
    updateSendButtonState();
    welcomeHero.classList.add("hidden");

    // Reset textarea height
    promptTextarea.value = "";
    promptTextarea.style.height = "24px";

    // 1. Render User Message Bubble
    appendUserTurn(query);

    // 2. Create Assistant Turn Holder with Thinking Accordion
    const { turnEl, thinkingAccordion, thinkingLabel, thinkingList, responseContainer } = createAssistantTurn();
    const startTime = performance.now();
    let stepCount = 0;

    try {
      const response = await fetch("/api/v1/agent/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: query,
          history: conversationHistory
        })
      });

      if (!response.ok) {
        throw new Error(`Lỗi máy chủ (${response.status}): ${response.statusText}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";
      let finalAnswerContent = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop();

        for (const lineBlock of lines) {
          const line = lineBlock.trim();
          if (line.startsWith("data:")) {
            const jsonStr = line.replace(/^data:\s*/, "").trim();
            if (!jsonStr) continue;

            try {
              const step = JSON.parse(jsonStr);
              stepCount++;

              if (step.type === "thought") {
                thinkingAccordion.style.display = "block";
                appendThinkingStep(thinkingList, "thought", "Suy nghĩ", step.content);
              } else if (step.type === "action") {
                thinkingAccordion.style.display = "block";
                const toolName = step.metadata?.tool || "Tool";
                appendThinkingStep(thinkingList, "action", `Gọi: ${toolName}`, step.content);
              } else if (step.type === "observation") {
                appendThinkingStep(thinkingList, "observation", "Kết quả Công cụ", step.content, true);
              } else if (step.type === "final_answer") {
                finalAnswerContent = step.content;
                renderMarkdown(responseContainer, finalAnswerContent);
                if (step.metadata?.token_usage) {
                  currentTotalTokens += step.metadata.token_usage.total_tokens || 0;
                  tokensCounter.textContent = currentTotalTokens;
                }
              } else if (step.type === "error") {
                renderMarkdown(responseContainer, `> ⚠️ **Lỗi:** ${step.content}`);
              }
            } catch (jsonErr) {
              console.warn("Parse SSE Error:", jsonErr);
            }
          }
        }
        scrollArea.scrollTop = scrollArea.scrollHeight;
      }

      // Finish thinking animation
      const durationSeconds = ((performance.now() - startTime) / 1000).toFixed(1);
      if (stepCount > 0) {
        thinkingLabel.innerHTML = `<span>✨ Đã suy nghĩ trong ${durationSeconds}s (${stepCount} bước)</span>`;
      } else {
        thinkingAccordion.style.display = "none";
      }

      // Append to history
      conversationHistory.push({ role: "user", content: query });
      if (finalAnswerContent) {
        conversationHistory.push({ role: "assistant", content: finalAnswerContent });
      }

    } catch (err) {
      renderMarkdown(responseContainer, `> ❌ **Không thể kết nối đến Agent:** ${err.message}`);
    } finally {
      isGenerating = false;
      updateSendButtonState();
      scrollArea.scrollTop = scrollArea.scrollHeight;
    }
  }

  function appendUserTurn(text) {
    const turn = document.createElement("div");
    turn.className = "chat-turn user";
    turn.innerHTML = `<div class="user-bubble">${escapeHtml(text)}</div>`;
    messagesStream.appendChild(turn);
    scrollArea.scrollTop = scrollArea.scrollHeight;
  }

  function createAssistantTurn() {
    const turn = document.createElement("div");
    turn.className = "chat-turn assistant";

    turn.innerHTML = `
      <div class="assistant-avatar">⚡</div>
      <div class="assistant-turn-content">
        
        <!-- Thinking Accordion -->
        <div class="thinking-accordion" style="display:none;">
          <div class="thinking-summary">
            <div class="thinking-label-wrap">
              <div class="thinking-spinner"></div>
              <span class="thinking-label">Đang suy nghĩ và phân tích công cụ...</span>
            </div>
            <svg class="chevron-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="m6 9 6 6 6-6"/>
            </svg>
          </div>
          <div class="thinking-content" style="display:none;"></div>
        </div>

        <!-- Response Body -->
        <div class="response-markdown"></div>

        <!-- Action Bar -->
        <div class="turn-actions">
          <button type="button" class="btn-turn-action copy-btn" title="Sao chép câu trả lời">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
              <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
            </svg>
            <span>Sao chép</span>
          </button>
        </div>

      </div>
    `;

    messagesStream.appendChild(turn);

    const thinkingAccordion = turn.querySelector(".thinking-accordion");
    const thinkingSummary = turn.querySelector(".thinking-summary");
    const thinkingLabel = turn.querySelector(".thinking-label");
    const thinkingList = turn.querySelector(".thinking-content");
    const responseContainer = turn.querySelector(".response-markdown");
    const copyBtn = turn.querySelector(".copy-btn");

    // Toggle Accordion open/close
    thinkingSummary.addEventListener("click", () => {
      const isHidden = thinkingList.style.display === "none";
      thinkingList.style.display = isHidden ? "flex" : "none";
      const chevron = thinkingSummary.querySelector(".chevron-icon");
      if (chevron) {
        chevron.style.transform = isHidden ? "rotate(180deg)" : "rotate(0deg)";
      }
    });

    // Copy response text
    copyBtn.addEventListener("click", () => {
      const text = responseContainer.innerText;
      navigator.clipboard.writeText(text).then(() => {
        copyBtn.innerHTML = `<span>✓ Đã sao chép</span>`;
        setTimeout(() => {
          copyBtn.innerHTML = `
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
              <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
            </svg>
            <span>Sao chép</span>
          `;
        }, 2000);
      });
    });

    return { turnEl: turn, thinkingAccordion, thinkingLabel, thinkingList, responseContainer };
  }

  function appendThinkingStep(container, type, badgeLabel, content, isCode = false) {
    const item = document.createElement("div");
    item.className = "thinking-step-item";

    const badge = `<span class="step-badge ${type}">${badgeLabel}</span>`;
    let body = "";
    if (isCode) {
      body = `<pre class="step-observation-code">${escapeHtml(content)}</pre>`;
    } else {
      body = `<div style="color: var(--text-secondary);">${escapeHtml(content)}</div>`;
    }

    item.innerHTML = `${badge}${body}`;
    container.appendChild(item);
  }

  function renderMarkdown(container, markdownText) {
    // Simple fast markdown parser for clean presentation
    let html = escapeHtml(markdownText);

    // Code blocks ```code```
    html = html.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
      return `<pre><code>${code.trim()}</code></pre>`;
    });

    // Inline code `code`
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

    // Bold **text**
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');

    // Lists
    html = html.replace(/^\* (.*$)/gim, '<li>$1</li>');
    html = html.replace(/^- (.*$)/gim, '<li>$1</li>');

    // Line breaks to paragraphs
    const paragraphs = html.split("\n\n").map(p => {
      if (p.startsWith("<pre>") || p.startsWith("<li>")) return p;
      return `<p>${p.replace(/\n/g, "<br>")}</p>`;
    }).join("");

    container.innerHTML = paragraphs;
  }

  function escapeHtml(str) {
    if (!str) return "";
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  loadConfig();
});
