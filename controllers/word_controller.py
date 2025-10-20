# 2025-10-20 - 단어 관리 기능 구현 - WordController
# 파일 위치: controllers/word_controller.py - v2

import sys
import os

# models 및 utils 경로를 sys.path에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.word_model import WordModel
from utils.csv_processor import CsvProcessor # ⚠️ CSV Processor 임포트

class WordController:
    """
    단어 관련 로직(CRUD, 검색, 필터링)을 처리하고
    WordModel과 WordManagerView 사이를 중재합니다.
    """
    def __init__(self):
        self.model = WordModel()
        self.csv_processor = CsvProcessor() # ⚠️ CsvProcessor 인스턴스 생성

    # --- 조회 및 검색 ---

    def get_all_active_words(self) -> list:
        """
        논리적으로 삭제되지 않은 모든 단어 목록을 조회합니다.
        :return: 단어 리스트 (딕셔너리 형태)
        """
        # 정렬: 최신 단어가 상단에 오도록 word_id를 기준으로 내림차순 정렬
        query = "is_deleted = 0 ORDER BY word_id DESC"
        return self.model.find_all(where_clause=query)

    def search_words(self, search_term: str) -> list:
        """
        영어 단어 또는 한국어 의미를 기준으로 단어를 검색합니다.
        :param search_term: 검색어
        :return: 검색된 단어 리스트
        """
        term = search_term.strip()
        if not term:
            return self.get_all_active_words()

        # 대소문자 구분 없이 검색 (%LIKE% 사용)
        like_term = f"%{term}%"
        
        # word_model에서 find_all 쿼리 빌딩 방식을 따릅니다.
        # 단어 목록 조회 시 is_deleted=0 조건을 항상 유지합니다.
        where_clause = "(english LIKE ? OR korean LIKE ?) AND is_deleted = 0"
        params = (like_term, like_term)
        
        # 정렬: 검색 결과는 일치도보다는 단순 ID 내림차순으로 표시
        query = f"{where_clause} ORDER BY word_id DESC"
        
        return self.model.find_all(where_clause=query, params=params)

    # --- 카테고리 관리 ---
    
    def get_all_categories(self) -> list:
        """
        현재 DB에 존재하는 모든 카테고리 목록을 조회합니다.
        :return: 카테고리 이름 문자열 리스트
        """
        # DB에서 중복 없이 카테고리 목록을 가져옵니다.
        # SQLite의 GROUP BY를 사용합니다.
        query = """
            SELECT DISTINCT category 
            FROM words 
            WHERE is_deleted = 0 AND category IS NOT NULL AND category != ''
            ORDER BY category ASC
        """
        results = self.model.db.execute_query(query)
        # 결과는 [{'category': 'A'}, {'category': 'B'}, ...] 형태이므로 문자열 리스트로 변환
        return [row['category'] for row in results if row.get('category')]
        
    # --- CRUD ---

    def add_word(self, english: str, korean: str, category: str, memo: str) -> bool:
        """
        새 단어를 추가합니다.
        :return: 성공 시 True, 실패 시 False
        """
        if not english or not korean:
            print("ERROR: English or Korean fields are empty.")
            return False
            
        # WordModel.insert_word는 내부적으로 통계 초기화까지 처리합니다.
        return self.model.insert_word(english.strip(), korean.strip(), category.strip(), memo.strip()) == 1

    def edit_word(self, word_id: int, english: str, korean: str, category: str, memo: str) -> bool:
        """
        기존 단어 정보를 수정합니다.
        :return: 성공 시 True, 실패 시 False
        """
        if not english or not korean:
            print("ERROR: English or Korean fields are empty.")
            return False
            
        data = {
            'english': english.strip(),
            'korean': korean.strip(),
            'category': category.strip(),
            'memo': memo.strip()
        }
        
        return self.model.update(word_id, data) == 1

    def delete_word(self, word_id: int) -> bool:
        """
        단어를 논리적으로 삭제합니다.
        :return: 성공 시 True, 실패 시 False
        """
        # BaseModel의 delete 메서드를 사용하여 is_deleted = 1로 설정
        return self.model.delete(word_id) == 1

    def toggle_favorite(self, word_id: int, is_favorite: int) -> bool:
        """
        단어의 즐겨찾기 상태를 전환하고 업데이트합니다.
        :return: 성공 시 True, 실패 시 False
        """
        # is_favorite는 0 또는 1 (int)
        new_state = 1 if is_favorite == 0 else 0
        return self.model.update(word_id, {'is_favorite': new_state}) == 1
        
    # --- CSV 처리 ---
    
    def import_words_from_csv(self, filepath: str) -> (int, int):
        """
        CSV 파일을 읽어 단어 목록을 일괄 삽입합니다.
        :param filepath: CSV 파일 경로
        :return: (성공적으로 삽입된 단어 수, 건너뛴 행 수)
        """
        try:
            words_to_insert, skipped_count = self.csv_processor.import_words(filepath)
            
            if not words_to_insert:
                return 0, skipped_count

            # WordModel의 일괄 삽입 메서드 사용
            inserted_count = self.model.insert_multiple_words(words_to_insert)
            
            return inserted_count, skipped_count
            
        except Exception as e:
            # CSV Processor에서 발생한 예외를 다시 발생시켜 View가 처리하도록 함
            raise Exception(f"CSV 가져오기 실패: {e}") from e

    def export_all_active_words_to_csv(self, filepath: str) -> int:
        """
        활성 상태의 모든 단어 목록을 CSV 파일로 내보냅니다.
        :param filepath: 저장할 CSV 파일 경로
        :return: 성공적으로 내보낸 단어 수
        """
        # 활성 상태의 모든 단어 조회
        words = self.get_all_active_words()
        
        try:
            exported_count = self.csv_processor.export_words(filepath, words)
            return exported_count
        except Exception as e:
            raise Exception(f"CSV 내보내기 실패: {e}") from e
