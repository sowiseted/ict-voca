# 2025-10-20 - 단어 관리 기능 구현 - CSV 파일 입출력 유틸리티
# 파일 위치: utils/csv_processor.py - v1

import csv
import os

class CsvProcessor:
    """
    단어 목록을 CSV 파일로 가져오거나 내보내는 유틸리티 클래스입니다.
    CSV 형식: english, korean, category, memo
    """

    # CSV 파일의 헤더 순서를 정의합니다. 이 순서에 맞게 입출력이 진행됩니다.
    HEADERS = ['english', 'korean', 'category', 'memo']

    def __init__(self):
        pass

    def import_words(self, filepath: str) -> (list, int):
        """
        주어진 CSV 파일에서 단어 데이터를 읽어옵니다.
        :param filepath: CSV 파일 경로
        :return: (성공적으로 읽은 단어 데이터 리스트, 건너뛴 행 수)
        """
        words = []
        skipped_count = 0
        
        if not os.path.exists(filepath):
            # 파일이 없으면 빈 리스트 반환
            return words, 0

        try:
            # 인코딩 문제 해결을 위해 'utf-8-sig' 사용 (BOM을 포함한 UTF-8 처리)
            with open(filepath, 'r', newline='', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                
                # CSV 헤더 검증 (최소한 'english'와 'korean'은 필수)
                if not all(h in reader.fieldnames for h in ['english', 'korean']):
                    raise ValueError("CSV 파일 헤더에 'english' 또는 'korean' 필드가 누락되었습니다.")
                
                for row in reader:
                    english = row.get('english', '').strip()
                    korean = row.get('korean', '').strip()
                    
                    # 필수 데이터 검증: 영어 단어와 한국어 의미가 모두 있어야 함
                    if not english or not korean:
                        skipped_count += 1
                        continue

                    # 데이터 정규화 및 기본값 설정
                    words.append({
                        'english': english,
                        'korean': korean,
                        'category': row.get('category', '기본').strip() or '기본',
                        'memo': row.get('memo', '').strip()
                    })

            return words, skipped_count

        except Exception as e:
            print(f"ERROR: CSV import failed: {e}")
            raise

    def export_words(self, filepath: str, data: list) -> int:
        """
        단어 데이터 리스트를 CSV 파일로 내보냅니다.
        :param filepath: 저장할 CSV 파일 경로
        :param data: 내보낼 단어 데이터 리스트 (딕셔너리 형태)
        :return: 성공적으로 내보낸 행의 수
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=self.HEADERS)
                
                # 헤더 쓰기
                writer.writeheader()
                
                # 데이터 쓰기
                written_count = 0
                for row in data:
                    # 데이터 키를 HEADERS에 맞춥니다.
                    export_row = {
                        'english': row.get('english', ''),
                        'korean': row.get('korean', ''),
                        'category': row.get('category', ''),
                        'memo': row.get('memo', '')
                    }
                    writer.writerow(export_row)
                    written_count += 1

            return written_count

        except Exception as e:
            print(f"ERROR: CSV export failed: {e}")
            raise
