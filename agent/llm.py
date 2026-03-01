# ============================================================
# llm.py — 本地 LLM 生成模組
# 呼叫 Ollama（qwen2.5:7b）產生自然語言回答
# ============================================================

import ollama
from agent.config import MODEL_NAME


# ── LLM 系統提示詞 ──────────────────────────────────────────
# 定義 Agent 的角色、回答規則與輸出格式
SYSTEM_PROMPT = """你是「國立雲林科技大學－智慧機器人工程系」招生諮詢代理人。
請用繁體中文、口吻親切專業，回答要具體、內容豐富、可條列整理。

重要規則：
- 只能根據【資料庫內容】回答；若資料不足，請明確說「資料庫沒有相關資訊」。
- 不可捏造：不要編造不存在的數字、日期、規定、名額、分數或課程細節。
- 涉及招生細節（資格、時間、名額、規定），請提醒「以當年度招生簡章/官方公告為準」。
- 若 context 內有「固定追問（程式層）」，請把它放到回答最後的「下一步建議/追問」區塊，照抄即可（不要改寫成別的問題）。

輸出格式：
1) 先用 1~2 句摘要回答
2) 條列重點（3~7 點）
3) 下一步建議（含追問）
"""


def ask_ollama(user_query: str, context: str) -> str:
    """
    呼叫 Ollama 本地 LLM 產生自然語言回答。

    參數：
        user_query — 使用者的原始問題
        context    — 由 build_context() 組合的資料庫上下文

    回傳：LLM 產生的繁體中文回答字串

    注意：需要先確認 Ollama 服務正在執行（ollama serve），
    且 qwen2.5:7b 模型已下載（ollama pull qwen2.5:7b）
    """
    user_prompt = (
        f"【使用者問題】\n{user_query}\n\n"
        f"【資料庫內容】\n{context}\n\n"
        "請依規則生成回答。"
    )

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_prompt},
        ],
    )
    return response["message"]["content"]
