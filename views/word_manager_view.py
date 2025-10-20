# 2025-10-20 - 단어 관리 기능 구현 - 단어 관리 View
# 파일 위치: views/word_manager_view.py - v2

from PyQt5.QtWidgets import (\
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, \
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, \
    QMessageBox, QAbstractItemView, QLabel, QAction, QMenu, \
    QFileDialog # ⚠️ QFileDialog 임포트
)
from PyQt5.QtCore import Qt, QTimer # ⚠️ QTimer 임포트
from PyQt5.QtGui import QIcon, QFont

import sys
import os

# controller 및 dialog 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from controllers.word_controller import WordController
from views.add_edit_word_dialog import AddEditWordDialog

class WordManagerView(QWidget):
    """
    메인 윈도우의 '단어 관리' 탭 내용을 담당하는 위젯입니다.
    단어 목록 표시, 검색, 추가/수정/삭제, CSV 임포트/엑스포트 버튼을 포함합니다.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = WordController()
        self._setup_ui()
        self._connect_signals()
        self.load_words() # 초기 데이터 로드

    def _setup_ui(self):
        """UI 컴포넌트를 설정하고 레이아웃을 구성합니다."""
        main_layout = QVBoxLayout(self)
        
        # 1. 검색 및 액션 버튼 영역
        control_layout = QHBoxLayout()
        
        # 검색 창
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("영어 단어 또는 한국어 의미 검색...")
        control_layout.addWidget(self.search_input, 1) # 공간 비율 1
        
        # 액션 버튼
        self.btn_search = QPushButton("검색")
        self.btn_add = QPushButton("단어 추가")
        self.btn_import = QPushButton("CSV 가져오기") # ⚠️ CSV 버튼
        self.btn_export = QPushButton("CSV 내보내기") # ⚠️ CSV 버튼
        
        control_layout.addWidget(self.btn_search)
        control_layout.addWidget(self.btn_add)
        control_layout.addSpacing(10) # 기능별 그룹 분리
        control_layout.addWidget(self.btn_import)
        control_layout.addWidget(self.btn_export)
        
        main_layout.addLayout(control_layout)
        
        # 2. 단어 테이블 영역
        self.word_table = QTableWidget()
        self.word_table.setColumnCount(6)
        self.word_table.setHorizontalHeaderLabels([
            "ID", "즐겨찾기", "영어 단어", "한국어 의미", "카테고리", "메모"
        ])
        
        # ID 컬럼 숨김 (데이터 관리용)
        self.word_table.setColumnHidden(0, True) 
        # 테이블 스타일 및 동작 설정
        self.word_table.setSelectionBehavior(QAbstractItemView.SelectRows) # 행 전체 선택
        self.word_table.setSelectionMode(QAbstractItemView.SingleSelection) # 단일 행 선택
        self.word_table.setEditTriggers(QAbstractItemView.NoEditTriggers) # 편집 불가
        
        # 헤더 늘리기: 영어/한국어/메모가 공간을 나누어 가집니다.
        header = self.word_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents) # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents) # 즐겨찾기
        header.setSectionResizeMode(2, QHeaderView.Stretch) # 영어 단어 (남는 공간 할당)
        header.setSectionResizeMode(3, QHeaderView.Stretch) # 한국어 의미
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents) # 카테고리
        header.setSectionResizeMode(5, QHeaderView.Stretch) # 메모 (남는 공간 할당)

        main_layout.addWidget(self.word_table)
        
        # 3. 상태 표시 라벨 (총 단어 수 등)
        self.status_label = QLabel("총 0개의 단어가 등록되어 있습니다.")
        main_layout.addWidget(self.status_label)


    def _connect_signals(self):
        """UI 이벤트 시그널을 처리 메서드에 연결합니다."""
        # 버튼 연결
        self.btn_add.clicked.connect(self._show_add_word_dialog)
        self.btn_search.clicked.connect(self.search_and_load_words)
        self.search_input.returnPressed.connect(self.search_and_load_words) # Enter 키로 검색
        
        # ⚠️ CSV 버튼 연결
        self.btn_import.clicked.connect(self._import_csv_dialog)
        self.btn_export.clicked.connect(self._export_csv_dialog)
        
        # 테이블 이벤트 연결
        self.word_table.doubleClicked.connect(self._show_edit_word_dialog) # 더블 클릭으로 수정
        self.word_table.setContextMenuPolicy(Qt.CustomContextMenu) # 우클릭 메뉴 활성화
        self.word_table.customContextMenuRequested.connect(self._show_context_menu)
        
    def load_words(self, words: list = None):
        """
        단어 목록을 로드하여 테이블에 표시합니다.
        words가 None이면 모든 단어를 DB에서 조회합니다.
        """
        # 검색 결과가 없으면 전체 단어를 로드
        if words is None:
            words = self.controller.get_all_active_words()
            
        self.word_table.setRowCount(len(words))
        
        for row_idx, word in enumerate(words):
            word_id = word.get('word_id', -1)
            is_favorite = word.get('is_favorite', 0)
            
            # ID (숨김)
            id_item = QTableWidgetItem(str(word_id))
            id_item.setData(Qt.UserRole, word_id) # ID를 Qt.UserRole에 저장하여 데이터 접근 용이
            id_item.setTextAlignment(Qt.AlignCenter)
            self.word_table.setItem(row_idx, 0, id_item)
            
            # 즐겨찾기
            fav_char = "★" if is_favorite == 1 else "☆"
            fav_item = QTableWidgetItem(fav_char)
            fav_item.setData(Qt.UserRole, is_favorite) # 실제 상태 값을 UserRole에 저장
            fav_item.setTextAlignment(Qt.AlignCenter)
            self.word_table.setItem(row_idx, 1, fav_item)
            
            # 영어 단어
            english_item = QTableWidgetItem(word.get('english', ''))
            self.word_table.setItem(row_idx, 2, english_item)
            
            # 한국어 의미
            korean_item = QTableWidgetItem(word.get('korean', ''))
            self.word_table.setItem(row_idx, 3, korean_item)
            
            # 카테고리
            category_item = QTableWidgetItem(word.get('category', ''))
            category_item.setTextAlignment(Qt.AlignCenter)
            self.word_table.setItem(row_idx, 4, category_item)
            
            # 메모
            memo_item = QTableWidgetItem(word.get('memo', ''))
            self.word_table.setItem(row_idx, 5, memo_item)
            
        self.status_label.setText(f"총 {len(words)}개의 단어가 등록되어 있습니다.")

    def search_and_load_words(self):
        """검색창의 텍스트로 단어를 검색하고 결과를 테이블에 로드합니다."""
        search_term = self.search_input.text().strip()
        words = self.controller.search_words(search_term)
        self.load_words(words)

    # --- 단어 추가/수정/삭제/즐겨찾기 ---

    def _show_add_word_dialog(self):
        """새 단어 추가 다이얼로그를 표시합니다."""
        # ⚠️ AddEditWordDialog가 카테고리 목록을 로드할 수 있도록 controller를 전달합니다.
        dialog = AddEditWordDialog(self, controller=self.controller) 
        dialog.word_saved.connect(self._handle_word_saved)
        dialog.exec_()
        
    def _show_edit_word_dialog(self):
        """선택된 단어의 수정 다이얼로그를 표시합니다."""
        word_id = self._get_selected_word_id()
        if word_id is None:
            QMessageBox.warning(self, "선택 오류", "수정할 단어를 먼저 선택해 주세요.", QMessageBox.Ok)
            return
            
        # 선택된 단어의 전체 데이터를 가져옵니다. (컨트롤러에 ID로 조회하는 메서드가 필요할 수 있으나,)
        # 현재는 테이블에서 직접 데이터를 가져와 딕셔너리를 구성합니다.
        try:
            row = self.word_table.selectionModel().selectedRows()[0].row()
            word_data = {
                'word_id': word_id,
                'english': self.word_table.item(row, 2).text(),
                'korean': self.word_table.item(row, 3).text(),
                'category': self.word_table.item(row, 4).text(),
                'memo': self.word_table.item(row, 5).text(),
            }
            # ⚠️ AddEditWordDialog가 카테고리 목록을 로드할 수 있도록 controller를 전달합니다.
            dialog = AddEditWordDialog(self, word_data=word_data, controller=self.controller)
            dialog.word_saved.connect(self._handle_word_saved)
            dialog.exec_()

        except IndexError:
            QMessageBox.warning(self, "선택 오류", "유효한 단어를 선택해 주세요.", QMessageBox.Ok)
            
    def _handle_word_saved(self, saved_data: dict):
        """단어 추가/수정 다이얼로그에서 저장 완료 시 호출됩니다."""
        is_edit = 'word_id' in saved_data
        word_id = saved_data.get('word_id')
        
        success = False
        if is_edit and word_id is not None:
            # 수정 모드
            success = self.controller.edit_word(
                word_id, saved_data['english'], saved_data['korean'], saved_data['category'], saved_data['memo']
            )
        else:
            # 추가 모드
            success = self.controller.add_word(
                saved_data['english'], saved_data['korean'], saved_data['category'], saved_data['memo']
            )
            
        if success:
            # 전체 목록을 다시 로드하여 테이블을 갱신합니다.
            self.load_words() 
            QMessageBox.information(self, "성공", "단어 정보가 성공적으로 저장되었습니다.", QMessageBox.Ok)
        else:
            QMessageBox.critical(self, "오류", "단어 저장에 실패했습니다. (중복 단어 확인, 로그 참조)", QMessageBox.Ok)

    def _delete_selected_word(self):
        """선택된 단어를 삭제(논리 삭제)합니다."""
        word_id = self._get_selected_word_id()
        if word_id is None:
            return

        reply = QMessageBox.question(self, '단어 삭제', 
            '선택한 단어를 정말로 삭제하시겠습니까?', 
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            if self.controller.delete_word(word_id):
                # UI에서 해당 행 제거
                selected_rows = self.word_table.selectionModel().selectedRows()
                if selected_rows:
                    self.word_table.removeRow(selected_rows[0].row())
                self.load_words() # 단어 수 업데이트를 위해 전체 로드 호출
                QMessageBox.information(self, "성공", "단어가 성공적으로 삭제되었습니다.", QMessageBox.Ok)
            else:
                QMessageBox.critical(self, "오류", "단어 삭제에 실패했습니다.", QMessageBox.Ok)

    def _toggle_favorite_selected(self):
        """선택된 단어의 즐겨찾기 상태를 전환합니다."""
        word_id = self._get_selected_word_id()
        if word_id is None:
            return

        selected_rows = self.word_table.selectionModel().selectedRows()
        if not selected_rows:
            return

        row = selected_rows[0].row()
        fav_item = self.word_table.item(row, 1) # 즐겨찾기 컬럼
        
        # Qt.UserRole에 저장된 실제 상태 값(0 또는 1)을 가져옵니다.
        current_state = fav_item.data(Qt.UserRole) if fav_item.data(Qt.UserRole) is not None else 0
        
        success = self.controller.toggle_favorite(word_id, current_state)
        
        if success:
            # UI 업데이트
            new_state = 1 if current_state == 0 else 0
            fav_item.setText("★" if new_state == 1 else "☆")
            fav_item.setData(Qt.UserRole, new_state)
        else:
            QMessageBox.critical(self, "오류", "즐겨찾기 상태 변경에 실패했습니다.", QMessageBox.Ok)
            
    # --- 우클릭 메뉴 ---
    
    def _show_context_menu(self, pos):
        """테이블에서 마우스 우클릭 시 컨텍스트 메뉴를 표시합니다."""
        # 선택된 행이 있을 때만 메뉴 표시
        if not self.word_table.selectionModel().selectedRows():
            return
            
        menu = QMenu()
        
        edit_action = QAction("단어 수정", self)
        edit_action.triggered.connect(self._show_edit_word_dialog)
        
        delete_action = QAction("단어 삭제", self)
        delete_action.triggered.connect(self._delete_selected_word)
        
        # 즐겨찾기 상태에 따라 액션 텍스트 변경
        current_state = self.word_table.selectionModel().selectedRows()[0].data(Qt.UserRole)
        toggle_fav_text = "즐겨찾기 해제" if current_state == 1 else "즐겨찾기 설정"
        toggle_fav_action = QAction(toggle_fav_text, self)
        toggle_fav_action.triggered.connect(self._toggle_favorite_selected)

        menu.addAction(edit_action)
        menu.addAction(delete_action)
        menu.addSeparator()
        menu.addAction(toggle_fav_action)
        
        menu.exec_(self.word_table.mapToGlobal(pos))
        
    def _get_selected_word_id(self):
        """테이블에서 선택된 행의 word_id를 반환합니다."""
        selected_rows = self.word_table.selectionModel().selectedRows()
        if not selected_rows:
            return None
        
        # 첫 번째 선택된 행의 0번 컬럼 (ID 컬럼)의 UserRole 데이터
        item = self.word_table.item(selected_rows[0].row(), 0)
        return item.data(Qt.UserRole) if item else None

    # --- CSV Import/Export 로직 ---
    
    def _import_csv_dialog(self):
        """CSV 파일을 선택하고 단어를 가져오는 다이얼로그를 표시합니다."""
        # QFileDialog를 사용하여 파일 선택
        filepath, _ = QFileDialog.getOpenFileName(
            self, 
            "CSV 파일 가져오기", 
            "", 
            "CSV Files (*.csv);;All Files (*)"
        )

        if filepath:
            try:
                inserted_count, skipped_count = self.controller.import_words_from_csv(filepath)
                
                # 가져오기 성공 메시지
                msg = f"CSV 가져오기 성공!\n\n"
                msg += f"✅ 성공적으로 추가된 단어 수: {inserted_count}개\n"
                if skipped_count > 0:
                    msg += f"⚠️ 필수 정보 누락으로 건너뛴 행 수: {skipped_count}개\n"
                msg += "\n*이미 존재하는 단어(영어 기준)는 자동으로 건너뛰었습니다."
                
                QMessageBox.information(self, "CSV 가져오기 완료", msg, QMessageBox.Ok)
                
                # 데이터 갱신
                self.load_words()
                
            except Exception as e:
                QMessageBox.critical(self, "CSV 가져오기 오류", str(e), QMessageBox.Ok)


    def _export_csv_dialog(self):
        """활성 단어 목록을 CSV 파일로 내보내는 다이얼로그를 표시합니다."""
        # QFileDialog를 사용하여 파일 저장 경로 선택
        filepath, _ = QFileDialog.getSaveFileName(
            self, 
            "CSV 파일 내보내기", 
            "단어장_목록.csv", # 기본 파일명
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if filepath:
            try:
                exported_count = self.controller.export_all_active_words_to_csv(filepath)
                
                # 내보내기 성공 메시지
                QMessageBox.information(self, "CSV 내보내기 완료", 
                    f"✅ {exported_count}개의 단어를 다음 경로에 성공적으로 내보냈습니다:\n{filepath}", 
                    QMessageBox.Ok)
                
            except Exception as e:
                QMessageBox.critical(self, "CSV 내보내기 오류", str(e), QMessageBox.Ok)
