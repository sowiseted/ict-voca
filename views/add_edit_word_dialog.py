# 2025-10-20 - 단어 관리 기능 구현 - 단어 추가/수정 다이얼로그
# 파일 위치: views/add_edit_word_dialog.py - v2

from PyQt5.QtWidgets import (\
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, \
    QLineEdit, QTextEdit, QLabel, QPushButton, \
    QMessageBox, QComboBox\
)
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtGui import QFont, QIcon

class AddEditWordDialog(QDialog):
    """
    새 단어 추가 및 기존 단어 수정을 위한 모달 다이얼로그.
    """
    # 단어 추가 또는 수정 완료 시 데이터를 담아 외부로 시그널을 보냄
    word_saved = pyqtSignal(dict) 

    # ⚠️ 생성자에 controller를 필수로 받도록 수정
    def __init__(self, parent=None, word_data=None, controller=None):
        super().__init__(parent)
        self.word_data = word_data # 수정 모드일 경우 기존 데이터
        self.is_edit_mode = word_data is not None
        self.controller = controller # WordController 인스턴스 (카테고리 로드용)
        
        self.setWindowTitle("단어 수정" if self.is_edit_mode else "새 단어 추가")
        self.setGeometry(200, 200, 500, 450) # 세로 크기 조정 (메모 영역 확보)
        
        self._setup_ui()
        self._load_categories() # ⚠️ 카테고리 로드
        self._load_data()

    def _setup_ui(self):
        """다이얼로그의 UI 레이아웃을 설정합니다."""
        main_layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        # 1. 영어 단어 입력
        self.english_input = QLineEdit()
        self.english_input.setPlaceholderText("예: consequence")
        # 수정 모드에서는 영어 단어(PK 역할)를 변경할 수 없도록 제한 (UI 안정성)
        if self.is_edit_mode:
            self.english_input.setReadOnly(True)
            self.english_input.setStyleSheet("background-color: #EEEEEE;")
        
        form_layout.addRow(QLabel("영어 단어 *"), self.english_input)
        
        # 2. 한국어 의미 입력
        self.korean_input = QLineEdit()
        self.korean_input.setPlaceholderText("예: 결과, 중요성")
        form_layout.addRow(QLabel("한국어 의미 *"), self.korean_input)
        
        # 3. 카테고리 선택/입력 (QComboBox)
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True) # 직접 입력 허용
        self.category_combo.setPlaceholderText("예: 수능, 토익, 고급")
        form_layout.addRow(QLabel("카테고리"), self.category_combo)
        
        # 4. 메모 입력 (QTextEdit)
        self.memo_input = QTextEdit()
        self.memo_input.setPlaceholderText("추가적인 예문이나 설명 등 메모를 입력하세요.")
        self.memo_input.setMinimumHeight(100) # 메모 영역 확보
        form_layout.addRow(QLabel("메모"), self.memo_input)
        
        main_layout.addLayout(form_layout)

        # 버튼 영역
        button_layout = QHBoxLayout()
        self.btn_save = QPushButton("저장")
        self.btn_cancel = QPushButton("취소")
        
        button_layout.addStretch(1)
        button_layout.addWidget(self.btn_save)
        button_layout.addWidget(self.btn_cancel)
        
        main_layout.addLayout(button_layout)
        
        # 시그널 연결
        self.btn_save.clicked.connect(self._validate_and_save)
        self.btn_cancel.clicked.connect(self.reject)

    def _load_categories(self):
        """WordController를 통해 DB에서 카테고리 목록을 로드하여 콤보박스에 채웁니다."""
        if self.controller:
            categories = self.controller.get_all_categories()
            self.category_combo.addItem("기본") # 기본 카테고리 추가
            if categories:
                self.category_combo.addItems(categories)

    def _load_data(self):
        """수정 모드일 경우 기존 단어 데이터를 UI 필드에 채웁니다."""
        if self.is_edit_mode and self.word_data:
            # 기본 데이터 로드
            self.english_input.setText(self.word_data.get('english', ''))
            self.korean_input.setText(self.word_data.get('korean', ''))
            self.memo_input.setText(self.word_data.get('memo', ''))
            
            category = self.word_data.get('category', '기본')
            
            # 카테고리 콤보박스 설정
            index = self.category_combo.findText(category, Qt.MatchFixedString)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
            else:
                # 목록에 없는 카테고리일 경우 사용자 정의로 추가
                self.category_combo.addItem(category)
                self.category_combo.setCurrentText(category)
            
            # 영어 단어는 PK 역할을 하므로 수정 모드에서는 비활성화
            # self.english_input.setReadOnly(True) 
            
    def _validate_and_save(self):
        """입력 필드를 검증하고 데이터를 저장합니다."""
        english = self.english_input.text().strip()
        korean = self.korean_input.text().strip()
        category = self.category_combo.currentText().strip()
        memo = self.memo_input.toPlainText().strip()
        
        # 필수 필드 검증
        if not english:
            QMessageBox.warning(self, "입력 오류", "영어 단어를 입력해 주세요.", QMessageBox.Ok)
            self.english_input.setFocus()
            return
        if not korean:
            QMessageBox.warning(self, "입력 오류", "한국어 의미를 입력해 주세요.", QMessageBox.Ok)
            self.korean_input.setFocus()
            return

        # 카테고리가 비어있으면 "기본"으로 설정
        if not category:
            category = "기본"

        # 최종 저장할 데이터 딕셔너리
        saved_data = {
            'english': english,
            'korean': korean,
            'category': category,
            'memo': memo,
        }
        
        # 수정 모드일 경우 word_id 추가
        if self.is_edit_mode and self.word_data:
            saved_data['word_id'] = self.word_data.get('word_id')
        
        # 시그널 방출 및 다이얼로그 닫기
        self.word_saved.emit(saved_data)
        self.accept()
