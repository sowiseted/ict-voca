-- 2025-10-20 - DB 및 모델 기초 - SQLite 테이블 생성 DDL
-- 파일 위치: database/schema.sql - v2 (스키마 완성)

-- SQLite는 INTEGER PRIMARY KEY를 사용하면 자동으로 AUTOINCREMENT를 적용합니다.
-- TEXT 타입은 ISO 8601 형식의 날짜/시간을 저장하는 데 사용됩니다.

-- 1. 단어 정보 테이블 (words)
-- 설계서 1.2 단어 관련 데이터 항목 기반
CREATE TABLE IF NOT EXISTS words (
    word_id INTEGER PRIMARY KEY,           -- 단어 고유 식별자 (PK)
    english TEXT NOT NULL UNIQUE,          -- 영어 단어 (중복 불가)
    korean TEXT NOT NULL,                  -- 한국어 의미
    category TEXT,                         -- 카테고리 (예: 수능, 토익)
    memo TEXT,                             -- 단어별 메모
    is_favorite INTEGER DEFAULT 0,         -- 즐겨찾기 여부 (0:false, 1:true)
    is_deleted INTEGER DEFAULT 0,          -- 논리 삭제 여부
    created_date TEXT NOT NULL,            -- 생성일시 (ISO 8601)
    modified_date TEXT NOT NULL            -- 수정일시 (ISO 8601)
);

-- 2. 단어 통계 테이블 (word_statistics)
-- 설계서 1.4 학습 통계 관련 데이터 항목 기반
CREATE TABLE IF NOT EXISTS word_statistics (
    stats_id INTEGER PRIMARY KEY,          -- 통계 고유 식별자 (PK)
    word_id INTEGER NOT NULL UNIQUE,       -- 대상 단어 ID (FK: words)
    correct_count INTEGER DEFAULT 0,       -- 정답 횟수
    incorrect_count INTEGER DEFAULT 0,     -- 오답 횟수
    last_studied_date TEXT,                -- 마지막 학습 일시 (ISO 8601)
    created_date TEXT NOT NULL,
    modified_date TEXT NOT NULL,
    FOREIGN KEY (word_id) REFERENCES words(word_id) ON DELETE CASCADE
);

-- 3. 사용자 설정 테이블 (user_settings)
-- 설계서 1.8 사용자 설정 관련 데이터 항목 기반
CREATE TABLE IF NOT EXISTS user_settings (
    setting_key TEXT PRIMARY KEY,          -- 설정 키 (PK)
    setting_value TEXT NOT NULL,           -- 설정 값
    setting_type TEXT NOT NULL,            -- 값 타입 (string, integer, boolean)
    description TEXT,                      -- 설정 설명
    modified_date TEXT NOT NULL            -- 수정일시 (ISO 8601)
);

-- 4. 학습 세션 테이블 (learning_sessions)
-- 설계서 1.5 학습 관리 관련 데이터 항목 기반 - 학습 시작/종료 기록
CREATE TABLE IF NOT EXISTS learning_sessions (
    session_id INTEGER PRIMARY KEY,        -- 세션 고유 식별자 (PK)
    session_type TEXT NOT NULL,            -- 세션 유형 (예: 'flashcard', 'exam')
    start_time TEXT NOT NULL,              -- 시작 시간
    end_time TEXT,                         -- 종료 시간
    total_words INTEGER DEFAULT 0,         -- 학습한 총 단어 수
    correct_count INTEGER DEFAULT 0,       -- 정답 수
    incorrect_count INTEGER DEFAULT 0      -- 오답 수
);

-- 5. 학습 이력 테이블 (learning_history)
-- 설계서 1.5 학습 관리 관련 데이터 항목 기반 - 개별 단어 학습 이력
CREATE TABLE IF NOT EXISTS learning_history (
    history_id INTEGER PRIMARY KEY,        -- 이력 고유 식별자 (PK)
    session_id INTEGER NOT NULL,           -- 세션 ID (FK: learning_sessions)
    word_id INTEGER NOT NULL,              -- 단어 ID (FK: words)
    is_correct INTEGER NOT NULL,           -- 정답 여부 (1: 정답, 0: 오답)
    time_taken INTEGER,                    -- 응답 시간 (초)
    studied_date TEXT NOT NULL,            -- 학습 일시
    FOREIGN KEY (session_id) REFERENCES learning_sessions(session_id) ON DELETE CASCADE,
    FOREIGN KEY (word_id) REFERENCES words(word_id) ON DELETE CASCADE
);

-- 6. 시험 이력 테이블 (exam_history)
-- 설계서 1.6 시험 관리 관련 데이터 항목 기반 - 시험 메타 정보
CREATE TABLE IF NOT EXISTS exam_history (
    exam_id INTEGER PRIMARY KEY,           -- 시험 고유 식별자 (PK)
    exam_name TEXT,                        -- 시험 이름 또는 설명
    start_time TEXT NOT NULL,              -- 시험 시작 시간
    end_time TEXT,                         -- 시험 종료 시간
    total_questions INTEGER NOT NULL,      -- 총 문제 수
    correct_count INTEGER DEFAULT 0,       -- 정답 수
    score REAL DEFAULT 0.0                 -- 점수
);

-- 7. 시험 문제 상세 테이블 (exam_questions)
-- 설계서 1.6 시험 관리 관련 데이터 항목 기반 - 개별 문제의 상세 기록
CREATE TABLE IF NOT EXISTS exam_questions (
    question_id INTEGER PRIMARY KEY,       -- 문제 고유 식별자 (PK)
    exam_id INTEGER NOT NULL,              -- 시험 ID (FK: exam_history)
    word_id INTEGER NOT NULL,              -- 대상 단어 ID (FK: words)
    question_type TEXT NOT NULL,           -- 문제 유형 (예: '단답형', '객관식')
    user_answer TEXT,                      -- 사용자 입력 답
    is_correct INTEGER NOT NULL,           -- 정답 여부
    FOREIGN KEY (exam_id) REFERENCES exam_history(exam_id) ON DELETE CASCADE,
    FOREIGN KEY (word_id) REFERENCES words(word_id) ON DELETE CASCADE
);

-- 8. 오답 노트 테이블 (wrong_note)
-- 설계서 1.7 오답 노트 관련 데이터 항목 기반
CREATE TABLE IF NOT EXISTS wrong_note (
    wrong_id INTEGER PRIMARY KEY,          -- 오답 노트 고유 식별자 (PK)
    word_id INTEGER NOT NULL UNIQUE,       -- 오답 단어 ID (FK: words)
    wrong_count INTEGER DEFAULT 1,         -- 총 오답 횟수
    last_wrong_date TEXT NOT NULL,         -- 마지막으로 틀린 일시
    is_mastered INTEGER DEFAULT 0,         -- 재학습 완료 여부 (1: 완료, 0: 미완료)
    created_date TEXT NOT NULL,
    modified_date TEXT NOT NULL,
    FOREIGN KEY (word_id) REFERENCES words(word_id) ON DELETE CASCADE
);

-- 9. 초기 설정 데이터 삽입
-- user_settings 테이블에 초기 설정값 (config.py 기반) 삽입
INSERT OR IGNORE INTO user_settings (setting_key, setting_value, setting_type, description, modified_date) VALUES
('daily_word_goal', '50', 'integer', '일일 학습 목표 단어 수', datetime('now')),
('daily_time_goal', '30', 'integer', '일일 학습 목표 시간 (분)', datetime('now')),
('current_theme', 'light', 'string', '현재 UI 테마 (light/dark)', datetime('now'));
