# ============================================================
# database.py — 資料庫查詢模組
# 負責連線 MySQL 並查詢各資料表
# ============================================================

from typing import List, Dict

import mysql.connector

from agent.config import DB_CONFIG
from agent.scoring import score_text


def get_conn():
    """
    建立並回傳 MySQL 資料庫連線。
    連線設定來自 config.py 的 DB_CONFIG。
    """
    return mysql.connector.connect(**DB_CONFIG)


def query_faq(keywords: List[str], limit: int = 18) -> List[Dict]:
    """
    搜尋 faq 資料表。

    搜尋方式：對每個關鍵字用 LIKE 搜尋 question、answer、tags 三個欄位。
    結果以 score_text() 計分後取 Top-8 筆回傳。

    參數：
        keywords — 關鍵字清單（來自 extract_keywords）
        limit    — 資料庫查詢上限（預設18，之後再 Python 端篩選）

    回傳：最多 8 筆 FAQ 字典，每筆附有 _score 欄位
    """
    # 建立 WHERE 子句：每個關鍵字對應一個 OR 條件
    clauses, params = [], []
    for kw in keywords:
        like = f"%{kw}%"
        clauses.append("(question LIKE %s OR answer LIKE %s OR tags LIKE %s)")
        params.extend([like, like, like])

    # 若無關鍵字則查全部
    where_sql = " OR ".join(clauses) if clauses else "1=1"
    sql = f"""
        SELECT id, question, answer, tags, audience
        FROM faq
        WHERE {where_sql}
        LIMIT %s
    """
    params.append(limit)

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # 計分並排序，取 Top-8
    for r in rows:
        joined = f"{r.get('question','')} {r.get('answer','')} {r.get('tags','')}"
        r["_score"] = score_text(joined, keywords)
    rows.sort(key=lambda x: x["_score"], reverse=True)
    return rows[:8]


def query_curriculum(keywords: List[str], limit: int = 12) -> List[Dict]:
    """
    搜尋 curriculum 課程資料表。

    搜尋欄位：course_name、category、skills、description
    結果取 Top-6 筆回傳。
    """
    clauses, params = [], []
    for kw in keywords:
        like = f"%{kw}%"
        clauses.append("(course_name LIKE %s OR category LIKE %s OR skills LIKE %s OR description LIKE %s)")
        params.extend([like, like, like, like])

    where_sql = " OR ".join(clauses) if clauses else "1=1"
    sql = f"""
        SELECT id, year, course_name, category, skills, description
        FROM curriculum
        WHERE {where_sql}
        LIMIT %s
    """
    params.append(limit)

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # 計分並排序，取 Top-6
    for r in rows:
        joined = f"{r.get('course_name','')} {r.get('category','')} {r.get('skills','')} {r.get('description','')}"
        r["_score"] = score_text(joined, keywords)
    rows.sort(key=lambda x: x["_score"], reverse=True)
    return rows[:6]


def query_admissions(keywords: List[str], limit: int = 10) -> List[Dict]:
    """
    搜尋 admissions 招生資料表。

    搜尋欄位：admission_type、eligibility、required_docs、selection_method、timeline、notes
    結果取 Top-5 筆回傳。
    """
    clauses, params = [], []
    for kw in keywords:
        like = f"%{kw}%"
        clauses.append(
            "(admission_type LIKE %s OR eligibility LIKE %s OR required_docs LIKE %s"
            " OR selection_method LIKE %s OR timeline LIKE %s OR notes LIKE %s)"
        )
        params.extend([like, like, like, like, like, like])

    where_sql = " OR ".join(clauses) if clauses else "1=1"
    sql = f"""
        SELECT id, admission_type, eligibility, required_docs, selection_method, timeline, notes
        FROM admissions
        WHERE {where_sql}
        LIMIT %s
    """
    params.append(limit)

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # 計分並排序，取 Top-5
    for r in rows:
        joined = " ".join([
            r.get("admission_type", ""), r.get("eligibility", ""),
            r.get("required_docs", ""), r.get("selection_method", ""),
            r.get("timeline", ""), r.get("notes", ""),
        ])
        r["_score"] = score_text(joined, keywords)
    rows.sort(key=lambda x: x["_score"], reverse=True)
    return rows[:5]


def query_department_info() -> List[Dict]:
    """
    查詢系所介紹資料表，回傳第一筆（通常只有一筆）。
    """
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT id, dept_name, intro, features, competencies, suitable_for, contact"
        " FROM department_info LIMIT 1"
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows
