# ============================================================
# core.py — Agent 核心主流程
# 整合所有模組，提供 run_agent() 函數供 CLI 和 API 共用
# ============================================================

from typing import Dict

from agent.config import INTENTS
from agent.keywords import extract_keywords
from agent.intent import classify_intent
from agent.database import (
    query_faq,
    query_curriculum,
    query_admissions,
    query_department_info,
)
from agent.followup import auto_followups
from agent.context import build_context
from agent.llm import ask_ollama
from agent.logger import save_log


def run_agent(user_query: str) -> Dict:
    """
    招生代理人的完整執行流程（CLI 和 API 共用此函數）。

    執行步驟：
    1. 意圖分類（判斷問題類型）
    2. 關鍵字抽取（含同義詞展開）
    3. 依意圖決定查詢哪些資料表
    4. 查詢各資料表（FAQ、課程、招生、系所）
    5. 產生自動追問清單
    6. 組合 Context 上下文
    7. 呼叫 LLM 產生回答
    8. 附上 FAQ 引用 id
    9. 寫入對話記錄
    10. 回傳結果 dict

    參數：
        user_query — 使用者的自然語言問題

    回傳 dict：
    {
        "answer":       str,        # LLM 產生的完整回答
        "intent":       str,        # 意圖分類結果
        "keywords":     list[str],  # 抽取到的關鍵字
        "used_faq_ids": list[int],  # 引用的 FAQ id 清單
        "used_tables":  list[str],  # 查詢過的資料表清單
    }
    """
    # 步驟 1：意圖分類
    intent = classify_intent(user_query)

    # 步驟 2：關鍵字抽取
    keywords = extract_keywords(user_query)

    # 步驟 3：決定要查詢哪些資料表
    tables_for_intent = INTENTS[intent]["tables"]
    used_tables = ["faq"]  # faq 是基礎，一定查

    # 步驟 4：查詢各資料表
    faq_rows = query_faq(keywords)

    dept_rows = []
    curriculum_rows = []
    admissions_rows = []

    if "department_info" in tables_for_intent:
        dept_rows = query_department_info()
        used_tables.append("department_info")

    if "admissions" in tables_for_intent:
        admissions_rows = query_admissions(keywords)
        used_tables.append("admissions")

    if "curriculum" in tables_for_intent:
        curriculum_rows = query_curriculum(keywords)
        used_tables.append("curriculum")

    # 步驟 5：產生自動追問清單
    followups = auto_followups(intent, faq_count=len(faq_rows))

    # 步驟 6：組合 LLM 上下文
    context = build_context(
        intent=intent,
        faq=faq_rows,
        curriculum=curriculum_rows,
        admissions=admissions_rows,
        dept=dept_rows,
        followups=followups,
    )

    # 步驟 7：呼叫 LLM 產生回答
    answer = ask_ollama(user_query, context)

    # 步驟 8：在回答末尾附上 FAQ 引用 id（提升可追溯性）
    used_faq_ids = [r["id"] for r in faq_rows[:5]] if faq_rows else []
    if used_faq_ids:
        ref_ids_str = ", ".join(str(i) for i in used_faq_ids[:3])
        answer += f"\n\n（本次參考 FAQ id：{ref_ids_str}）"

    # 步驟 9：寫入對話記錄
    save_log(
        user_query=user_query,
        intent=intent,
        keywords=keywords,
        used_faq_ids=used_faq_ids,
        used_tables=used_tables,
        response=answer,
    )

    # 步驟 10：回傳結果
    return {
        "answer":       answer,
        "intent":       intent,
        "keywords":     keywords,
        "used_faq_ids": used_faq_ids,
        "used_tables":  used_tables,
    }
