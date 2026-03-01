# ============================================================
# intent.py — 意圖分類模組
# 判斷使用者問題屬於哪一種意圖類別
# ============================================================

from agent.config import INTENTS
from agent.keywords import normalize


# 意圖判斷的優先順序（越前面的越先判斷）
# 避免同一句話被誤分類到錯誤的意圖
INTENT_ORDER = ["admissions", "curriculum", "interview", "career", "difficulty", "dept"]


def classify_intent(user_query: str) -> str:
    """
    依關鍵字規則判斷使用者問題的意圖。

    判斷流程：
    1. 依 INTENT_ORDER 順序逐一檢查
    2. 只要問題中出現該意圖的任一關鍵字，立刻回傳該意圖
    3. 若全部都沒有命中，回傳 'general'（兜底）

    回傳值為 INTENTS 中的 key 字串，例如：
    'admissions', 'curriculum', 'interview', 'career',
    'difficulty', 'dept', 'general'
    """
    q = normalize(user_query).lower()

    for intent in INTENT_ORDER:
        for keyword in INTENTS[intent]["keywords"]:
            if keyword.lower() in q:
                return intent

    # 沒有命中任何意圖，回傳一般查詢
    return "general"
