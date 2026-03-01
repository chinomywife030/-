# ============================================================
# api/main.py — FastAPI 後端主程式
# 提供 REST API 介面，讓 Web UI 和外部裝置可以呼叫 Agent
# ============================================================

import os
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent.core import run_agent
from agent.logger import get_stats_data


# ── FastAPI 應用程式初始化 ──────────────────────────────────
app = FastAPI(
    title="招生諮詢代理人 API",
    description="國立雲林科技大學 智慧機器人工程系 招生問答系統",
    version="1.0.0",
)

# ── CORS 設定（開發環境允許所有來源）──────────────────────────
# 正式部署時應改為指定網域，例如 origins=["https://your-domain.com"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 靜態檔案掛載（Web Chat UI）────────────────────────────────
# 將 static/ 資料夾掛載為靜態檔案服務
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ── Pydantic 資料模型（Request / Response）────────────────────

class ChatRequest(BaseModel):
    """使用者聊天請求"""
    message: str  # 使用者輸入的問題


class ChatResponse(BaseModel):
    """Agent 回答結果"""
    answer: str           # LLM 產生的完整回答
    intent: str           # 意圖分類結果
    keywords: List[str]   # 抽取到的關鍵字
    used_faq_ids: List[int]  # 引用的 FAQ id 清單
    used_tables: List[str]   # 查詢過的資料表清單


class StatsResponse(BaseModel):
    """統計資料回應"""
    today_count: int                    # 今日問答數
    intent_stats: List[dict]            # 意圖統計清單
    top_keywords: List[List]            # 關鍵字 Top 10（[關鍵字, 次數]）
    top_faq_ids: List[List]             # FAQ id Top 10（[id, 次數]）


# ── API 路由 ────────────────────────────────────────────────

@app.get("/", response_class=FileResponse)
async def serve_index():
    """
    根路徑回傳 Web Chat UI 首頁（index.html）
    """
    index_path = os.path.join(STATIC_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="找不到 index.html，請確認 static/ 目錄存在")
    return FileResponse(index_path)


@app.get("/api/health")
async def health_check():
    """
    健康檢查端點，確認服務是否正常運行
    """
    return {"status": "ok", "message": "招生代理人服務運作中"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    主要問答端點：接收使用者問題，回傳 Agent 的回答。

    流程：
    1. 接收 JSON body：{"message": "使用者問題"}
    2. 呼叫 run_agent() 執行完整 Agent 流程
    3. 回傳結構化的回答結果

    若發生錯誤（如 Ollama 未啟動、DB 連線失敗），
    回傳 HTTP 500 並附上錯誤訊息。
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="問題不能為空")

    try:
        result = run_agent(request.message)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent 執行錯誤：{str(e)}。請確認 Ollama 服務與 MySQL 連線正常。",
        )

    return ChatResponse(**result)


@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    """
    統計資料端點：回傳對話記錄的統計分析。

    回傳內容：
    - 今日問答數
    - 各意圖觸發次數
    - 最常出現的關鍵字 Top 10
    - 最常被引用的 FAQ id Top 10
    """
    try:
        data = get_stats_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"取得統計資料失敗：{str(e)}")

    return StatsResponse(
        today_count=data["today_count"],
        intent_stats=data["intent_stats"],
        top_keywords=list(data["top_keywords"]),
        top_faq_ids=list(data["top_faq_ids"]),
    )
