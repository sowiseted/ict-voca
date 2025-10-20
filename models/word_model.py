# 2025-10-20 - 단어 관리 기능 구현 - Word Model
# 파일 위치: models/word_model.py - v2

import sys
import os
import sqlite3 # ⚠️ 트랜잭션 처리를 위해 임포트
from datetime import datetime

# BaseModel 및 db_connection 임포트를 위해 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.base_model import BaseModel

class WordModel(BaseModel):
    """
    단어 정보(words) 및 단어 통계(word_statistics) 테이블의
    데이터 관리 로직을 담당합니다.
    """
    
    TABLE_NAME = "words" 
    PRIMARY_KEY = "word_id"

    def __init__(self):
        super().__init__()
        
    def _get_current_time(self):
        """현재 시간을 ISO 8601 형식으로 반환합니다."""
        # 데이터 설계서의 날짜 형식 규칙(ISO 8601) 준수
        return datetime.now().isoformat(timespec='seconds')
        
    def insert_word(self, english: str, korean: str, category: str, memo: str) -> int:
        """
        새 단어를 words 테이블에 삽입하고, word_statistics 테이블에 초기 통계 데이터를 삽입합니다.
        두 작업은 하나의 트랜잭션으로 처리됩니다.
        :return: 성공 시 1, 실패 시 0
        """
        db_conn = self.db.conn # SQLite 연결 객체를 가져옵니다.
        
        if db_conn is None:
            print("ERROR: Database not connected.")
            return 0
            
        current_time = self._get_current_time()
        
        try:
            # 트랜잭션 시작 (자동 커밋 모드에서 수동 커밋/롤백을 위해 임시로 커밋 해제)
            db_conn.execute("BEGIN TRANSACTION")

            # --- 1단계: words 테이블 삽입 ---
            data = {
                'english': english,
                'korean': korean,
                'category': category or "기본",
                'memo': memo,
                'is_favorite': 0,
                'is_deleted': 0,
                'created_date': current_time,
                'modified_date': current_time
            }
            
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?'] * len(data))
            values = tuple(data.values())
            
            insert_word_query = f"INSERT INTO {self.TABLE_NAME} ({columns}) VALUES ({placeholders})"
            db_conn.execute(insert_word_query, values)
            
            # 마지막으로 삽입된 ID를 가져옵니다.
            new_word_id = db_conn.execute("SELECT last_insert_rowid()").fetchone()[0]

            # --- 2단계: word_statistics 테이블에 초기 데이터 삽입 ---
            stats_data = {
                'word_id': new_word_id,
                'correct_count': 0,
                'incorrect_count': 0,
                'last_studied_date': None,
                'created_date': current_time,
                'modified_date': current_time
            }
            stats_columns = ', '.join(stats_data.keys())
            stats_placeholders = ', '.join(['?'] * len(stats_data))
            stats_values = tuple(stats_data.values())
            
            insert_stats_query = f"INSERT INTO word_statistics ({stats_columns}) VALUES ({stats_placeholders})"
            db_conn.execute(insert_stats_query, stats_values)

            # 트랜잭션 커밋
            db_conn.commit()
            return 1 # 성공적으로 1개의 단어가 삽입되었음을 알림
            
        except sqlite3.IntegrityError as e:
            # UNIQUE 제약 조건 위반 (예: 이미 존재하는 단어)
            print(f"WARNING: Word already exists or integrity error: {e}. Rolling back.")
            db_conn.rollback()
            return 0
        except Exception as e:
            print(f"ERROR: Failed to insert word and stats. Rolling back transaction: {e}")
            db_conn.rollback()
            return 0
            
    def insert_multiple_words(self, words_list: list) -> int:
        """
        단어 리스트를 words 테이블에 일괄 삽입하고 word_statistics 테이블에 초기 데이터를 삽입합니다.
        단, 이미 존재하는 단어는 건너뜁니다.
        :param words_list: 삽입할 단어 데이터 딕셔너리 리스트
        :return: 성공적으로 삽입된 단어 수
        """
        db_conn = self.db.conn
        if db_conn is None:
            print("ERROR: Database not connected.")
            return 0
            
        current_time = self._get_current_time()
        inserted_count = 0
        
        try:
            db_conn.execute("BEGIN TRANSACTION")

            for word_data in words_list:
                english = word_data.get('english', '').strip()
                korean = word_data.get('korean', '').strip()
                category = word_data.get('category', '기본').strip()
                memo = word_data.get('memo', '').strip()

                if not english or not korean:
                    continue # 필수 필드 누락 시 건너뜀

                try:
                    # 1. words 테이블 삽입 데이터 준비
                    data = {
                        'english': english,
                        'korean': korean,
                        'category': category or "기본",
                        'memo': memo,
                        'is_favorite': 0,
                        'is_deleted': 0,
                        'created_date': current_time,
                        'modified_date': current_time
                    }
                    
                    columns = ', '.join(data.keys())
                    placeholders = ', '.join(['?'] * len(data))
                    values = tuple(data.values())
                    
                    insert_word_query = f"INSERT INTO {self.TABLE_NAME} ({columns}) VALUES ({placeholders})"
                    
                    # 2. words 테이블에 삽입 시도
                    # UNIQUE 제약 조건 위반 시 여기서 예외 발생
                    db_conn.execute(insert_word_query, values)
                    new_word_id = db_conn.execute("SELECT last_insert_rowid()").fetchone()[0]

                    # 3. word_statistics 테이블에 초기 데이터 삽입
                    stats_data = {
                        'word_id': new_word_id,
                        'correct_count': 0,
                        'incorrect_count': 0,
                        'last_studied_date': None,
                        'created_date': current_time,
                        'modified_date': current_time
                    }
                    stats_columns = ', '.join(stats_data.keys())
                    stats_placeholders = ', '.join(['?'] * len(stats_data))
                    stats_values = tuple(stats_data.values())
                    
                    insert_stats_query = f"INSERT INTO word_statistics ({stats_columns}) VALUES ({stats_placeholders})"
                    db_conn.execute(insert_stats_query, stats_values)

                    inserted_count += 1
                    
                except sqlite3.IntegrityError:
                    # 이미 존재하는 단어이므로 건너뜀 (UNIQUE 제약 조건 위반)
                    # print(f"WARNING: Word '{english}' already exists, skipping.")
                    continue
            
            db_conn.commit()
            return inserted_count
            
        except Exception as e:
            print(f"ERROR: Failed to insert multiple words. Rolling back transaction: {e}")
            db_conn.rollback()
            return 0
            
    def toggle_favorite(self, word_id: int, current_state: int) -> bool:
        """
        특정 단어의 즐겨찾기 상태를 전환합니다.
        :return: 성공 시 True, 실패 시 False
        """
        new_state = 1 if current_state == 0 else 0
        
        # BaseModel의 update 메서드를 사용하여 modified_date가 자동 갱신됩니다.
        return self.update(word_id, {'is_favorite': new_state}) == 1
