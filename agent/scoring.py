# ============================================================
# scoring.py — Top-K 相關性計分模組
# 計算資料庫檢索結果與使用者關鍵字的相關性分數
# ============================================================

from typing import List


def score_text(text: str, keywords: List[str]) -> int:
    """
    計算文字與關鍵字清單的相關性分數。

    計分方式：統計每個關鍵字在文字中出現的次數，加總後即為分數。
    分數越高 = 越相關，後續依此分數做 Top-K 排序。

    參數：
        text     — 要計分的文字（通常是資料庫某欄位的內容）
        keywords — 使用者問題中抽取出的關鍵字清單

    回傳：整數分數（0 以上）
    """
    t = (text or "").lower()
    return sum(t.count(kw.lower()) for kw in keywords)
