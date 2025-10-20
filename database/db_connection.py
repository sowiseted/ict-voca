# 2025-10-20 - DB 및 모델 기초 - 데이터베이스 연결 관리자 (Singleton)
# 파일 위치: database/db_connection.py - v2

import sqlite3
import os
import sys
from datetime import datetime

# 프로젝트 루트 디렉토리에서 config를 임포트 (main.py에서 실행될 경우)
# __file__이 현재 파일의 경로이므로, 상위 폴더의 config를 참조합니다.
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH, DB_DIR

class DatabaseConnection:
    """
    SQLite 데이터베이스 연결을 관리하는 싱글톤 클래스.
    모든 DB 상호작용은 이 클래스를 통해 이루어집니다.
    """
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        """싱글톤 패턴 구현"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.conn = None
            cls._instance.cursor = None
        return cls._instance

    def connect(self):
        """데이터베이스 연결을 설정하고 커서를 가져옵니다."""
        if self.conn is None:
            try:
                # DB 디렉토리가 존재하는지 확인 (main.py에서 했지만 안전을 위해)
                if not os.path.exists(DB_DIR):
                    os.makedirs(DB_DIR)
                
                # 연결: isolation_level=None 설정으로 자동 커밋을 끄고 명시적 트랜잭션을 사용
                # row_factory=sqlite3.Row 설정으로 컬럼 이름을 통해 데이터 접근 가능
                self.conn = sqlite3.connect(DB_PATH, isolation_level=None)
                self.conn.row_factory = sqlite3.Row
                self.cursor = self.conn.cursor()
                print(f"INFO: Database connected successfully to {DB_PATH}")
                return True
            except sqlite3.Error as e:
                print(f"FATAL ERROR: Database connection failed: {e}")
                self.conn = None
                self.cursor = None
                return False
        return True

    def close(self):
        """데이터베이스 연결을 닫습니다."""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None
            print("INFO: Database connection closed.")
            
    # --- 쿼리 실행 메서드 ---

    def execute_query(self, query, params=()):
        """SELECT 쿼리를 실행하고 결과를 딕셔너리 리스트로 반환합니다."""
        if not self.conn:
            print("ERROR: Database not connected.")
            return None
        try:
            self.cursor.execute(query, params)
            # Row 객체를 딕셔너리로 변환하여 반환 (dict()로 형변환)
            return [dict(row) for row in self.cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"ERROR: Query execution failed: {e}\nQuery: {query}\nParams: {params}")
            return None

    def execute_update(self, query, params=()):
        """INSERT, UPDATE, DELETE 쿼리를 실행하고 변경된 행의 수를 반환합니다."""
        if not self.conn:
            print("ERROR: Database not connected.")
            return 0
        
        # 단일 업데이트는 명시적 트랜잭션 없이 커밋
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return self.cursor.rowcount
        except sqlite3.Error as e:
            print(f"ERROR: Update execution failed. Rolling back: {e}\nQuery: {query}\nParams: {params}")
            self.conn.rollback() # execute_update는 트랜잭션이 아니지만, 안전을 위해 롤백 호출
            return 0
        
    def execute_transaction(self, queries_and_params: list) -> bool:
        """
        여러 쿼리를 하나의 트랜잭션으로 묶어 실행합니다.
        :param queries_and_params: [(query_str, params_tuple), ...] 형태의 리스트
        :return: 성공 시 True, 실패 시 False (자동 롤백)
        """
        if not self.conn:
            print("ERROR: Database not connected for transaction.")
            return False
        
        # 명시적 트랜잭션 시작
        self.cursor.execute("BEGIN TRANSACTION")
        
        try:
            for query, params in queries_and_params:
                self.cursor.execute(query, params)
            
            # 모든 쿼리가 성공하면 커밋
            self.conn.commit()
            return True
            
        except sqlite3.Error as e:
            # 오류 발생 시 롤백
            print(f"ERROR: Transaction failed. Rolling back. Error: {e}")
            self.conn.rollback()
            return False

    def execute_script(self, script):
        """SQL 스크립트(DDL 등)를 실행합니다."""
        if not self.conn:
            print("ERROR: Database not connected.")
            return False
        try:
            self.cursor.executescript(script)
            self.conn.commit()
            print("INFO: SQL script executed successfully.")
            return True
        except sqlite3.Error as e:
            print(f"ERROR: Script execution failed. Rolling back: {e}")
            self.conn.rollback()
            return False
            
# 싱글톤 인스턴스
db_connection = DatabaseConnection()
db_connection.connect()
