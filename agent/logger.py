# ============================================================
# logger.py — 對話記錄與統計模組
# 負責將問答結果寫入資料庫，並提供統計功能
# ============================================================

from typing import List, Dict
from collections import Counter

from agent.config import MODEL_NAME
from agent.database import get_conn


def save_log(
    user_query: str,
    intent: str,
    keywords: List[str],
    used_faq_ids: List[int],
    used_tables: List[str],
    response: str,
) -> None:
    """
    將一次問答的完整資訊寫入 chat_logs 資料表。

    儲存內容：使用者問題、意圖、關鍵字、引用的 FAQ id、
    查詢的資料表、模型名稱、回答內容、時間戳記

    用途：後續分析常見問題、評估回答品質、迭代改善系統
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO chat_logs
            (user_query, intent, keywords, used_faq_ids, used_tables, model_name, response)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            user_query,
            intent,
            ", ".join(keywords),
            ", ".join(map(str, used_faq_ids)) if used_faq_ids else "",
            ", ".join(used_tables),
            MODEL_NAME,
            response,
        ),
    )
    conn.commit()
    cur.close()
    conn.close()


def show_stats() -> None:
    """
    在終端機印出統計報告（CLI 專用版本）。

    統計內容：
    1. 意圖分配（各意圖被觸發幾次）
    2. 常見關鍵字 Top 10
    3. 最常被引用的 FAQ id Top 10
    4. 今日問答數

    用途：分析使用者常見問題，反推哪些 FAQ 需要補強
    """
    stats = get_stats_data()

    print("\n📊 系統統計（最近 500 筆 log）")
    print(f"- 今日問答數：{stats['today_count']}")

    print("\n1) 意圖統計（intent）")
    if stats["intent_stats"]:
        for item in stats["intent_stats"]:
            print(f"  - {item['intent']}: {item['count']}")
    else:
        print("  （目前沒有資料）")

    print("\n2) 最常出現的 keywords（Top 10）")
    for kw, cnt in stats["top_keywords"]:
        print(f"  - {kw}: {cnt}")

    print("\n3) 最常被引用的 FAQ id（Top 10）")
    for fid, cnt in stats["top_faq_ids"]:
        print(f"  - FAQ id {fid}: {cnt} 次")

    print("\n（提示）你可以用這些統計去補強 FAQ / tags，讓命中率更高。\n")


def get_stats_data() -> Dict:
    """
    查詢統計資料並回傳 dict（供 API 端點使用）。

    回傳格式：
    {
        "today_count": int,
        "intent_stats": [{"intent": str, "count": int}, ...],
        "top_keywords": [(關鍵字, 次數), ...],
        "top_faq_ids": [(faq_id, 次數), ...],
    }
    """
    conn = get_conn()
    cur = conn.cursor(dictionary=True)

    # 意圖統計
    cur.execute("""
        SELECT intent, COUNT(*) AS cnt
        FROM chat_logs
        GROUP BY intent
        ORDER BY cnt DESC
    """)
    intent_rows = cur.fetchall()

    # 今日問答數
    cur.execute("""
        SELECT COUNT(*) AS cnt
        FROM chat_logs
        WHERE DATE(created_at) = CURDATE()
    """)
    today_cnt = cur.fetchone()["cnt"]

    # 取最近 500 筆做關鍵字與 FAQ id 統計
    cur.execute(
        "SELECT keywords, used_faq_ids FROM chat_logs ORDER BY id DESC LIMIT 500"
    )
    rows = cur.fetchall()

    cur.close()
    conn.close()

    # 統計關鍵字出現次數
    kw_counter = Counter()
    faq_counter = Counter()

    for r in rows:
        # 解析關鍵字欄位（逗號分隔）
        kws = [k.strip() for k in (r.get("keywords") or "").split(",") if k.strip()]
        kw_counter.update(kws)

        # 解析 FAQ id 欄位（逗號分隔，需為數字）
        ids = [i.strip() for i in (r.get("used_faq_ids") or "").split(",") if i.strip().isdigit()]
        faq_counter.update(ids)

    return {
        "today_count": today_cnt,
        "intent_stats": [{"intent": r["intent"], "count": r["cnt"]} for r in intent_rows],
        "top_keywords": kw_counter.most_common(10),
        "top_faq_ids": faq_counter.most_common(10),
    }
