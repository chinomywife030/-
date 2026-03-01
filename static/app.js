// ============================================================
// app.js — Web Chat UI 前端邏輯
// 負責：送出問題、顯示回答、載入統計資料
// ============================================================

// ── DOM 元素取得 ─────────────────────────────────────────────
const chatBox    = document.getElementById("chatBox");
const userInput  = document.getElementById("userInput");
const sendBtn    = document.getElementById("sendBtn");
const statsBtn   = document.getElementById("statsBtn");
const statsModal = document.getElementById("statsModal");
const statsBody  = document.getElementById("statsBody");
const closeStats = document.getElementById("closeStats");
const overlay    = document.getElementById("modalOverlay");

// ── API 基底路徑（與後端同 origin，不需硬寫 localhost）───────
const API_BASE = "";


// ────────────────────────────────────────────────────────────
// 核心功能：送出問題、取得回答
// ────────────────────────────────────────────────────────────

/**
 * 送出使用者問題，呼叫 /api/chat，顯示 Agent 回答
 */
async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;

  // 顯示使用者訊息泡泡
  appendMessage("user", text);

  // 清空輸入框，鎖定送出按鈕
  userInput.value = "";
  autoResizeTextarea();
  setSending(true);

  // 顯示 Loading 動畫（等待 Agent 回答）
  const loadingEl = appendLoading();

  try {
    // 呼叫後端 API
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });

    // 移除 Loading 動畫
    loadingEl.remove();

    if (!response.ok) {
      const err = await response.json();
      appendMessage("agent", `⚠️ 發生錯誤：${err.detail || "未知錯誤"}`, null);
      return;
    }

    const data = await response.json();
    // 顯示 Agent 回答（附帶意圖與 FAQ 引用資訊）
    appendAgentMessage(data);

  } catch (err) {
    loadingEl.remove();
    appendMessage(
      "agent",
      "⚠️ 無法連線至後端服務。\n請確認 FastAPI 伺服器已啟動（uvicorn api.main:app --reload）。",
      null
    );
  } finally {
    setSending(false);
    userInput.focus();
  }
}


// ────────────────────────────────────────────────────────────
// UI 輔助函式
// ────────────────────────────────────────────────────────────

/**
 * 在聊天視窗新增一則訊息泡泡（使用者或一般訊息）
 *
 * @param {string} role  - "user" 或 "agent"
 * @param {string} text  - 訊息內容
 */
function appendMessage(role, text) {
  const msg = document.createElement("div");
  msg.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "👤" : "🤖";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  // 保留換行格式
  const p = document.createElement("p");
  p.className = "answer-text";
  p.textContent = text;
  bubble.appendChild(p);

  msg.appendChild(avatar);
  msg.appendChild(bubble);
  chatBox.appendChild(msg);
  scrollToBottom();
  return msg;
}

/**
 * 新增 Agent 回答訊息（附帶意圖分類與 FAQ 引用小標籤）
 *
 * @param {object} data - API 回傳的 ChatResponse 物件
 */
function appendAgentMessage(data) {
  const msg = document.createElement("div");
  msg.className = "message agent";

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "🤖";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  // 回答內容（保留換行）
  const answerP = document.createElement("p");
  answerP.className = "answer-text";
  answerP.textContent = data.answer;
  bubble.appendChild(answerP);

  // 底部小標籤：意圖分類 + 引用的 FAQ id
  const meta = document.createElement("div");
  meta.className = "meta-info";

  if (data.intent) {
    const intentTag = document.createElement("span");
    intentTag.className = "meta-tag";
    intentTag.textContent = `意圖：${translateIntent(data.intent)}`;
    meta.appendChild(intentTag);
  }

  if (data.used_faq_ids && data.used_faq_ids.length > 0) {
    const faqTag = document.createElement("span");
    faqTag.className = "meta-tag";
    faqTag.textContent = `FAQ：${data.used_faq_ids.slice(0, 3).join(", ")}`;
    meta.appendChild(faqTag);
  }

  if (data.keywords && data.keywords.length > 0) {
    const kwTag = document.createElement("span");
    kwTag.className = "meta-tag";
    kwTag.textContent = `關鍵字：${data.keywords.slice(0, 4).join("、")}`;
    meta.appendChild(kwTag);
  }

  bubble.appendChild(meta);
  msg.appendChild(avatar);
  msg.appendChild(bubble);
  chatBox.appendChild(msg);
  scrollToBottom();
}

/**
 * 顯示 Loading 動畫（等待 Agent 回答時使用）
 * @returns {HTMLElement} Loading 元素，移除時呼叫 .remove()
 */
function appendLoading() {
  const msg = document.createElement("div");
  msg.className = "message agent";

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "🤖";

  const bubble = document.createElement("div");
  bubble.className = "loading-bubble";
  bubble.innerHTML = `
    思考中
    <div class="dot-flashing">
      <span></span><span></span><span></span>
    </div>
  `;

  msg.appendChild(avatar);
  msg.appendChild(bubble);
  chatBox.appendChild(msg);
  scrollToBottom();
  return msg;
}

/**
 * 控制送出按鈕的啟用/停用狀態
 * @param {boolean} isSending - true = 正在等待，false = 可以送出
 */
function setSending(isSending) {
  sendBtn.disabled = isSending;
  userInput.disabled = isSending;
}

/**
 * 捲動聊天視窗到最底部
 */
function scrollToBottom() {
  chatBox.scrollIntoView({ behavior: "smooth", block: "end" });
  window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" });
}

/**
 * 將 API 回傳的英文意圖名稱轉為繁體中文
 */
function translateIntent(intent) {
  const map = {
    admissions: "招生",
    curriculum: "課程",
    career:     "出路",
    interview:  "面試/備審",
    dept:       "系所介紹",
    difficulty: "難度",
    general:    "一般",
  };
  return map[intent] || intent;
}

/**
 * 讓 textarea 自動根據內容調整高度
 */
function autoResizeTextarea() {
  userInput.style.height = "auto";
  userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";
}


// ────────────────────────────────────────────────────────────
// 統計 Modal
// ────────────────────────────────────────────────────────────

/**
 * 開啟統計 Modal 並載入資料
 */
async function openStats() {
  statsModal.classList.remove("hidden");
  overlay.classList.remove("hidden");
  statsBody.innerHTML = '<p class="loading-text">載入中...</p>';

  try {
    const res = await fetch(`${API_BASE}/api/stats`);
    if (!res.ok) throw new Error("取得統計失敗");
    const data = await res.json();
    renderStats(data);
  } catch (err) {
    statsBody.innerHTML = `<p class="loading-text">⚠️ 無法取得統計資料：${err.message}</p>`;
  }
}

/**
 * 關閉統計 Modal
 */
function closeStatsModal() {
  statsModal.classList.add("hidden");
  overlay.classList.add("hidden");
}

/**
 * 渲染統計資料到 Modal 內容區
 *
 * @param {object} data - API 回傳的 StatsResponse 物件
 */
function renderStats(data) {
  // 計算各橫條圖的最大值（用於相對長度計算）
  const maxIntent = Math.max(...(data.intent_stats || []).map(i => i.count), 1);
  const maxKw     = data.top_keywords && data.top_keywords.length > 0 ? data.top_keywords[0][1] : 1;
  const maxFaq    = data.top_faq_ids  && data.top_faq_ids.length  > 0 ? data.top_faq_ids[0][1]  : 1;

  /**
   * 建立橫條圖 HTML
   * @param {Array} items      - [[label, count], ...]
   * @param {number} maxVal    - 最大值（用於計算百分比）
   */
  function makeBarList(items, maxVal) {
    if (!items || items.length === 0) return "<p class='loading-text'>（無資料）</p>";
    return `<ul class="bar-list">` + items.map(([label, count]) => `
      <li class="bar-item">
        <span class="bar-label" title="${label}">${label}</span>
        <div class="bar-track">
          <div class="bar-fill" style="width:${Math.round(count / maxVal * 100)}%"></div>
        </div>
        <span class="bar-count">${count}</span>
      </li>
    `).join("") + `</ul>`;
  }

  function makeIntentBarList(items) {
    if (!items || items.length === 0) return "<p class='loading-text'>（無資料）</p>";
    return `<ul class="bar-list">` + items.map(item => `
      <li class="bar-item">
        <span class="bar-label" title="${translateIntent(item.intent)}">${translateIntent(item.intent)}</span>
        <div class="bar-track">
          <div class="bar-fill" style="width:${Math.round(item.count / maxIntent * 100)}%"></div>
        </div>
        <span class="bar-count">${item.count}</span>
      </li>
    `).join("") + `</ul>`;
  }

  statsBody.innerHTML = `
    <!-- 今日問答數 -->
    <div class="stat-section">
      <h3>今日問答數</h3>
      <div class="stat-today">${data.today_count}<span>次</span></div>
    </div>

    <!-- 意圖統計 -->
    <div class="stat-section">
      <h3>意圖分類統計</h3>
      ${makeIntentBarList(data.intent_stats)}
    </div>

    <!-- 常見關鍵字 -->
    <div class="stat-section">
      <h3>最常出現的關鍵字（Top 10）</h3>
      ${makeBarList(data.top_keywords, maxKw)}
    </div>

    <!-- 常引用的 FAQ -->
    <div class="stat-section">
      <h3>最常引用的 FAQ id（Top 10）</h3>
      ${makeBarList(data.top_faq_ids, maxFaq)}
    </div>
  `;
}


// ────────────────────────────────────────────────────────────
// 事件監聽器綁定
// ────────────────────────────────────────────────────────────

// 送出按鈕點擊
sendBtn.addEventListener("click", sendMessage);

// Enter 鍵送出（Shift+Enter 換行）
userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// textarea 自動調整高度
userInput.addEventListener("input", autoResizeTextarea);

// 統計按鈕
statsBtn.addEventListener("click", openStats);

// 關閉統計（按 X 或點擊背景遮罩）
closeStats.addEventListener("click", closeStatsModal);
overlay.addEventListener("click", closeStatsModal);

// 頁面載入後聚焦到輸入框
window.addEventListener("load", () => {
  userInput.focus();
});
