# 2025-10-20 - 환경 설정 - 전역 설정 상수 정의
# 파일 위치: config.py - v1

import os

# --- 애플리케이션 정보 ---
APP_TITLE = "Smart Vocab Builder"
APP_VERSION = "1.0.0"

# --- 데이터베이스 설정 ---
# 사용자 홈 디렉토리 내 숨김 폴더에 DB 파일을 저장하여 데이터 영속성을 확보합니다.
# (예: C:\Users\User\.smart_vocab_builder\vocab_builder.db)
DB_DIR = os.path.join(os.path.expanduser("~"), ".smart_vocab_builder")
DB_NAME = "vocab_builder.db"
DB_PATH = os.path.join(DB_DIR, DB_NAME)

# --- 리소스 경로 ---
# QSS (Qt Style Sheets) 및 기타 리소스 파일 경로 정의 (추후 사용)
RESOURCE_DIR = "resources"
STYLE_DIR = os.path.join(RESOURCE_DIR, "styles")
ICON_DIR = os.path.join(RESOURCE_DIR, "icons")

# --- 기본 학습 설정 ---
DEFAULT_DAILY_WORD_GOAL = 50  # 일일 학습 목표 (요구사항 F13 기반)
DEFAULT_THEME = "light"      # 기본 테마 (요구사항 F18 기반)
