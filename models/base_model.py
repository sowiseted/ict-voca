# 2025-10-20 - DB 및 모델 기초 - 기본 CRUD 모델
# 파일 위치: models/base_model.py - v1

from datetime import datetime
import sys
import os

# db_connection 임포트를 위해 상위 폴더 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_connection import db_connection

class BaseModel:
    """
    모든 데이터 모델이 상속받을 기본 CRUD 기능을 제공하는 추상 클래스.
    """
    
    # ⚠️ 상속받는 클래스에서 반드시 재정의해야 함
    TABLE_NAME = "" 
    PRIMARY_KEY = ""

    def __init__(self):
        self.db = db_connection

    # --- 유틸리티 메서드 ---
    
    def _get_current_time(self):
        """현재 시간을 ISO 8601 형식으로 반환합니다."""
        # 데이터 설계서의 날짜 형식 규칙(ISO 8601) 준수
        return datetime.now().isoformat(timespec='seconds')

    # --- 기본 CRUD 메서드 ---

    def find_all(self, where_clause="", params=()):
        """
        모든 레코드를 조회합니다.
        :param where_clause: WHERE 절 (예: "is_deleted = 0")
        :param params: WHERE 절에 바인딩할 파라미터 튜플
        :return: 레코드 리스트 (실패 시 None)
        """
        query = f"SELECT * FROM {self.TABLE_NAME}"
        if where_clause:
            query += f" WHERE {where_clause}"
        
        return self.db.execute_query(query, params)

    def find_by_id(self, pk_value):
        """
        PK 값으로 단일 레코드를 조회합니다.
        :param pk_value: 기본 키 값
        :return: 단일 레코드 딕셔너리 (없으면 None)
        """
        query = f"SELECT * FROM {self.TABLE_NAME} WHERE {self.PRIMARY_KEY} = ?"
        results = self.db.execute_query(query, (pk_value,))
        
        return results[0] if results else None

    def insert(self, data: dict):
        """
        새 레코드를 삽입합니다.
        :param data: 삽입할 데이터 (딕셔너리 형태)
        :return: 성공 시 1, 실패 시 0
        """
        # created_date와 modified_date 자동 추가
        current_time = self._get_current_time()
        data['created_date'] = current_time
        data['modified_date'] = current_time
        
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?'] * len(data))
        values = tuple(data.values())
        
        query = f"INSERT INTO {self.TABLE_NAME} ({columns}) VALUES ({placeholders})"
        return self.db.execute_update(query, values)

    def update(self, pk_value, data: dict):
        """
        기본 키로 레코드를 업데이트합니다.
        :param pk_value: 기본 키 값
        :param data: 업데이트할 데이터 (딕셔너리 형태)
        :return: 변경된 행의 수
        """
        # modified_date 자동 업데이트
        data['modified_date'] = self._get_current_time()
        
        set_clause = ', '.join([f"{col} = ?" for col in data.keys()])
        values = tuple(data.values()) + (pk_value,)
        
        query = f"UPDATE {self.TABLE_NAME} SET {set_clause} WHERE {self.PRIMARY_KEY} = ?"
        return self.db.execute_update(query, values)

    def delete(self, pk_value):
        """
        기본 키로 레코드를 논리적으로 삭제합니다 (is_deleted = 1).
        :param pk_value: 기본 키 값
        :return: 변경된 행의 수
        """
        data = {'is_deleted': 1}
        return self.update(pk_value, data)
        
    def hard_delete(self, pk_value):
        """
        기본 키로 레코드를 물리적으로 삭제합니다. (주의: 되돌릴 수 없음)
        :param pk_value: 기본 키 값
        :return: 변경된 행의 수
        """
        query = f"DELETE FROM {self.TABLE_NAME} WHERE {self.PRIMARY_KEY} = ?"
        return self.db.execute_update(query, (pk_value,))
