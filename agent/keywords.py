# ============================================================
# keywords.py — 關鍵字抽取模組
# 負責從使用者問題中抽取有意義的關鍵字，並補充同義詞
# ============================================================

import re
from typing import List

from agent.config import TAG_VOCAB, SYNONYMS, STOPWORDS


def normalize(text: str) -> str:
    """
    文字正規化：去除頭尾空白、合併多餘空格
    例如：「  請問  課程  怎麼選  」→「請問 課程 怎麼選」
    """
    return re.sub(r"\s+", " ", text.strip())


def extract_keywords(user_query: str, max_k: int = 12) -> List[str]:
    """
    從使用者問題中抽取關鍵字，最多回傳 max_k 個。

    抽取策略（依序執行）：
    1. 直接比對 TAG_VOCAB 中的標籤詞
    2. 利用 SYNONYMS 同義詞表，把俗語轉成標準關鍵字
    3. 用正規表達式切出英文單字與2~4字中文詞
    4. 過濾掉 STOPWORDS 停用詞
    """
    q = normalize(user_query)
    q_low = q.lower()
    keywords = set()

    # 步驟 1：比對 TAG_VOCAB 標籤詞
    for tag in TAG_VOCAB:
        if tag.lower() in q_low:
            keywords.add(tag)

    # 步驟 2：同義詞展開（把使用者用語對應到標準關鍵字）
    for standard_kw, synonyms in SYNONYMS.items():
        for syn in synonyms:
            if syn.lower() in q_low:
                keywords.add(standard_kw)

    # 步驟 3：切詞（英文單字 + 2~4字中文詞）
    tokens = re.findall(r"[a-zA-Z]+|[\u4e00-\u9fff]{2,4}", q)
    for token in tokens:
        if token not in STOPWORDS:
            keywords.add(token)

    return list(keywords)[:max_k]
