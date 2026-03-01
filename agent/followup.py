# ============================================================
# followup.py — 自動追問策略模組
# 根據意圖與資料量，決定要追問使用者哪些問題
# ============================================================

from typing import List


def auto_followups(intent: str, faq_count: int) -> List[str]:
    """
    根據當前意圖與 FAQ 命中數量，產生追問清單（最多 3 個）。

    追問邏輯：
    - 若 FAQ 命中太少（< 2）：詢問使用者身分與最關心的主題，幫助縮小範圍
    - 若意圖 = difficulty：詢問困難的來源，提供更精準的建議
    - 若意圖 = admissions：詢問招生管道，因不同管道規則差異大
    - 若意圖 = interview：詢問備審或面試，以及是否有作品/競賽

    參數：
        intent    — 意圖分類結果（classify_intent 的回傳值）
        faq_count — 本次查詢到的 FAQ 筆數

    回傳：追問字串清單（最多 3 個）
    """
    questions = []

    # 資料不足時：詢問使用者身分與關心主題
    if faq_count < 2:
        questions.append("你是「學生 / 家長 / 轉學生」哪一種身分呢？")
        questions.append("你最關心的是「課程 / 難度 / 出路 / 面試 / 招生」哪一塊？")

    # 難度意圖：詢問主要困難來源
    if intent == "difficulty":
        questions.append("你主要擔心的是「程式」、「數學」、「作業量/時間管理」，還是「專題實作」？")

    # 招生意圖：詢問招生管道
    if intent == "admissions":
        questions.append("你想問的是「個人申請」、「分科分發」，還是「轉學考」呢？（不同管道規則可能不同）")

    # 面試意圖：詢問備審還是面試，以及是否有作品
    if intent == "interview":
        questions.append("你目前是要準備「備審資料」還是「面試」？你有作品/競賽/專題可以分享嗎？")

    # 最多回傳 3 個追問
    return questions[:3]
