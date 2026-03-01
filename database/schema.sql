-- 招生代理人系統資料庫 Schema
-- 使用方式：在 phpMyAdmin 或 MySQL CLI 執行此檔案

CREATE DATABASE IF NOT EXISTS admission_agent
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE admission_agent;

-- ─────────────────────────────────────────────
-- 1. FAQ 知識庫（核心）
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS faq (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    tags        VARCHAR(255)  NOT NULL COMMENT '以逗號分隔的標籤，對應 TAG_VOCAB',
    question    TEXT          NOT NULL COMMENT '代表性問題',
    answer      TEXT          NOT NULL COMMENT '標準回答',
    priority    TINYINT       NOT NULL DEFAULT 5 COMMENT '1=最高, 10=最低',
    audience    VARCHAR(100)  DEFAULT NULL COMMENT '目標對象：學生/家長/轉學生/教師/全部',
    created_at  TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ─────────────────────────────────────────────
-- 2. 招生資料
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS admissions (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    admission_type   VARCHAR(100) NOT NULL COMMENT '個人申請/分科分發/轉學考',
    eligibility      TEXT         COMMENT '報考資格',
    required_docs    TEXT         COMMENT '所需文件',
    selection_method TEXT         COMMENT '甄選方式',
    timeline         TEXT         COMMENT '時程說明',
    notes            TEXT         COMMENT '備註'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ─────────────────────────────────────────────
-- 3. 課程資料
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS curriculum (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    year        TINYINT      NOT NULL COMMENT '年級 1~4',
    course_name VARCHAR(200) NOT NULL COMMENT '課程名稱',
    category    VARCHAR(100) COMMENT '必修/選修/實驗/專題',
    skills      TEXT         COMMENT '學到的技能',
    description TEXT         COMMENT '課程說明'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ─────────────────────────────────────────────
-- 4. 系所介紹
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS department_info (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    dept_name    VARCHAR(200) COMMENT '系所全名',
    intro        TEXT         COMMENT '系所簡介',
    features     TEXT         COMMENT '系所特色',
    competencies TEXT         COMMENT '核心能力',
    suitable_for TEXT         COMMENT '適合對象',
    contact      VARCHAR(300) COMMENT '聯絡資訊'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ─────────────────────────────────────────────
-- 5. 對話記錄
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_logs (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_query   TEXT         COMMENT '使用者問題',
    intent       VARCHAR(50)  COMMENT '意圖分類',
    keywords     TEXT         COMMENT '抽取關鍵字（逗號分隔）',
    used_faq_ids TEXT         COMMENT '引用的 FAQ id（逗號分隔）',
    used_tables  TEXT         COMMENT '查詢的資料表（逗號分隔）',
    model_name   VARCHAR(100) COMMENT '使用的 LLM 模型',
    response     TEXT         COMMENT 'Agent 回答',
    created_at   TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
