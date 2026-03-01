# ============================================================
# context.py — Context 組合模組
# 把資料庫查詢結果整理成 LLM 可引用的上下文字串
# ============================================================

from typing import List, Dict


def build_context(
    intent: str,
    faq: List[Dict],
    curriculum: List[Dict],
    admissions: List[Dict],
    dept: List[Dict],
    followups: List[str],
) -> str:
    """
    把各資料表的查詢結果組合成一個結構化的上下文字串，
    提供給 LLM 作為回答的依據。

    輸出格式採用【區塊標題】分隔，讓 LLM 容易解析：
    - 【意圖分類】
    - 【系所資料】
    - 【招生資料】
    - 【課程資料】
    - 【FAQ（可引用）】
    - 【固定追問（程式層）】
    """
    blocks = [f"【意圖分類】{intent}"]

    # 系所資料區塊
    if dept:
        d = dept[0]
        blocks.append(
            "【系所資料】\n"
            f"系名：{d.get('dept_name', '')}\n"
            f"簡介：{d.get('intro', '')}\n"
            f"特色：{d.get('features', '')}\n"
            f"核心能力：{d.get('competencies', '')}\n"
            f"適合對象：{d.get('suitable_for', '')}\n"
            f"聯絡：{d.get('contact', '')}"
        )

    # 招生資料區塊
    if admissions:
        lines = ["【招生資料】"]
        for i, a in enumerate(admissions, 1):
            lines.append(
                f"[A{i}] 類型：{a.get('admission_type', '')}\n"
                f"資格：{a.get('eligibility', '')}\n"
                f"資料：{a.get('required_docs', '')}\n"
                f"方式：{a.get('selection_method', '')}\n"
                f"時程：{a.get('timeline', '')}\n"
                f"備註：{a.get('notes', '')}"
            )
        blocks.append("\n".join(lines))

    # 課程資料區塊
    if curriculum:
        lines = ["【課程資料】"]
        for i, c in enumerate(curriculum, 1):
            lines.append(
                f"[C{i}] 年級：{c.get('year', '')}\n"
                f"課名：{c.get('course_name', '')}\n"
                f"類別：{c.get('category', '')}\n"
                f"技能：{c.get('skills', '')}\n"
                f"說明：{c.get('description', '')}"
            )
        blocks.append("\n".join(lines))

    # FAQ 區塊
    if faq:
        lines = ["【FAQ（可引用）】"]
        for i, f in enumerate(faq, 1):
            lines.append(
                f"[F{i}] (id={f.get('id')} tags={f.get('tags', '')})\n"
                f"Q: {f.get('question', '')}\n"
                f"A: {f.get('answer', '')}"
            )
        blocks.append("\n".join(lines))

    # 追問區塊（告知 LLM 要在回答末尾加上這些追問）
    if followups:
        blocks.append(
            "【固定追問（程式層）】\n" + "\n".join(f"- {q}" for q in followups)
        )

    return "\n\n".join(blocks)
