# 2025-10-20 - 핵심 환경 구성 - 애플리케이션 진입점 (UI 임포트 및 DB 로직 유지)
# 파일 위치: main.py - v4

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt # Qt 모듈 임포트 유지
from config import APP_TITLE, DB_DIR
# database/db_connection.py 및 schema.sql 임포트
from database.db_connection import db_connection

# views/main_window.py에서 실제 MainWindow를 임포트합니다.
from views.main_window import MainWindow

# ----------------------------------------------------------------------
# 1. 환경 설정 및 디렉토리 준비
# ----------------------------------------------------------------------
def setup_environment():
    """필수 디렉토리(DB 저장 경로)를 생성합니다."""
    print("--- 환경 설정 시작 ---")
    try:
        if not os.path.exists(DB_DIR):
            os.makedirs(DB_DIR)
            print(f"INFO: Database directory created at: {DB_DIR}")
        print("INFO: Environment setup successful.")
        return True
    except Exception as e:
        print(f"FATAL ERROR: Failed to set up environment directories: {e}")
        return False

# ----------------------------------------------------------------------
# 2. 데이터베이스 초기화
# ----------------------------------------------------------------------
def initialize_database():
    """DB 연결 후 스키마를 초기화합니다."""
    # DB 연결은 싱글톤 인스턴스를 통해 수행됩니다.
    if not db_connection.connect():
        print("FATAL ERROR: Failed to connect to database.")
        return False

    # 스키마 파일 경로 설정
    # main.py가 실행되는 위치를 기준으로 database/schema.sql 경로를 찾습니다.
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "schema.sql")

    try:
        # DB 파일이 방금 생성되었는지 확인하거나, 기존에 스키마가 로드되었는지 확인하는 로직은
        # execute_script 내부에서 IF NOT EXISTS를 통해 처리되므로, 항상 실행해도 무방합니다.

        if not os.path.exists(script_path):
            print(f"FATAL ERROR: Schema file not found at {script_path}")
            db_connection.close()
            return False

        with open(script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
            
        if db_connection.execute_script(sql_script):
            print("INFO: Database schema initialized successfully.")
            return True
        else:
            # execute_script 내부에서 오류 발생 시 db_connection.close()는 호출하지 않습니다.
            # db_connection의 오류 처리 로직에서 롤백만 수행하고 연결을 유지합니다.
            return False

    except Exception as e:
        print(f"FATAL ERROR: Error during DB schema initialization: {e}")
        db_connection.close()
        return False

# ----------------------------------------------------------------------
# 3. 애플리케이션 실행
# ----------------------------------------------------------------------
if __name__ == '__main__':
    # 1. 환경 설정
    if not setup_environment():
        sys.exit(1)
        
    # 2. DB 초기화 (DB 연결은 여기서 이루어집니다.)
    db_initialized = initialize_database()
    
    app = QApplication(sys.argv)
    
    # QStyle을 Fusion으로 설정하여 현대적인 느낌 부여
    app.setStyle("Fusion")
    
    # MainWindow에 DB 초기화 상태(bool)를 인자로 전달합니다.
    main_window = MainWindow(db_initialized) 
    
    main_window.show()
    sys.exit(app.exec_())
