# ============================================================
# cli.py — 命令列介面（CLI）入口點
# 保留原本的互動式對話體驗，以 run_agent() 為核心
# ============================================================

from agent.core import run_agent
from agent.logger import show_stats


def main():
    """
    招生 Agent 命令列互動主程式。

    支援指令：
    - 輸入問題：直接回答
    - :stats   ：顯示統計報告
    - exit     ：離開程式
    """
    print("=" * 70)
    print("🤖  招生 Agent — 國立雲林科技大學 智慧機器人工程系")
    print("    版本：v6（模組化 + FastAPI 支援版）")
    print("    LLM ：Ollama qwen2.5:7b（本地執行，無需 API Key）")
    print("=" * 70)
    print("指令說明：")
    print("  - 輸入招生相關問題，按 Enter 送出")
    print("  - 輸入 :stats  → 查看統計報告")
    print("  - 輸入 exit    → 離開程式")
    print("-" * 70 + "\n")

    while True:
        try:
            user_query = input("你想問什麼？> ").strip()
        except (EOFError, KeyboardInterrupt):
            # 處理 Ctrl+C 或 Ctrl+D
            print("\n（已離開）")
            break

        # 空白輸入忽略
        if not user_query:
            continue

        # 離開指令
        if user_query.lower() == "exit":
            print("感謝使用！再見！")
            break

        # 統計指令
        if user_query.strip() == ":stats":
            show_stats()
            continue

        # ── 執行 Agent 主流程 ─────────────────────────────
        print("\n思考中...\n")
        try:
            result = run_agent(user_query)
        except Exception as e:
            print(f"[錯誤] 執行 Agent 時發生問題：{e}")
            print("請確認 Ollama 服務正在執行，且 MySQL 資料庫連線正常。\n")
            continue

        # 印出回答與額外資訊
        print(result["answer"])
        print()
        print(f"（意圖：{result['intent']}  |  關鍵字：{', '.join(result['keywords'][:5])}）")
        print("-" * 70 + "\n")


if __name__ == "__main__":
    main()
