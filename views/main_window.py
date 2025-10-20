# 2025-10-20 - 핵심 데이터 모델 및 UI 기초 - 메인 윈도우 뼈대 구현
# 파일 위치: views/main_window.py - v2

import sys
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTabWidget, QLabel, QAction, QMenuBar, QStatusBar
)
# QDateTime과 QTimer를 상태바 시간 업데이트를 위해 임포트합니다.
from PyQt5.QtCore import Qt, QDateTime, QTimer 
from PyQt5.QtGui import QIcon

# config.py 임포트를 위해 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import APP_TITLE
from database.db_connection import db_connection # db_connection을 임포트합니다.

# ⚠️ PLACEHOLDER TABS: 실제 탭 내용은 다음 단계에서 구현됩니다.
class PlaceholderTab(QWidget):
    """각 탭에 들어갈 임시 위젯"""
    def __init__(self, title, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel(f"{title} 탭 내용 영역", self)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 24px; color: #757575;")
        layout.addWidget(label)

class MainWindow(QMainWindow):
    """
    Smart Vocab Builder의 메인 윈도우.
    화면 설계서를 기반으로 메뉴바, 탭 위젯, 상태바를 구성합니다.
    """
    # db_status 인자를 추가하여 main.py에서 전달받은 DB 초기화 상태를 받습니다.
    def __init__(self, db_status: bool, parent=None): 
        super().__init__(parent)
        self.db_status = db_status # DB 초기화 상태 저장
        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(800, 600)
        
        self._create_menu_bar()
        self._create_central_widget()
        self._create_tab_widget()
        self._create_status_bar()
        
        # UI 구성이 완료된 후 DB 상태 표시를 업데이트합니다.
        self._update_db_status()


    def _create_menu_bar(self):
        """메뉴바를 구성합니다 (파일, 편집, 보기, 도구, 도움말)."""
        menu_bar = QMenuBar()
        
        # 파일 메뉴
        file_menu = menu_bar.addMenu('파일(&F)')
        
        # 나가기 액션
        exit_action = QAction('종료', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 나머지 메뉴는 현재 기능이 없으므로 임시로만 추가
        menu_bar.addMenu('편집(&E)')
        menu_bar.addMenu('보기(&V)')
        menu_bar.addMenu('도구(&T)')
        menu_bar.addMenu('도움말(&H)')

        self.setMenuBar(menu_bar)

    def _create_central_widget(self):
        """메인 윈도우의 중앙 위젯을 설정합니다."""
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

    def _create_tab_widget(self):
        """메인 콘텐츠 영역인 탭 위젯을 구성합니다."""
        self.tab_widget = QTabWidget()
        self.tab_widget.setObjectName("MainTabWidget")
        
        # 임시 QSS 스타일 적용 (화면 설계 계획서의 라이트 모드 색상 일부 반영)
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { /* 탭 영역 */
                border: 1px solid #C4C4C3;
                background-color: white;
            }
            QTabBar::tab { /* 탭 버튼 스타일 */
                background: #E0E0E0;
                border: 1px solid #C4C4C3;
                padding: 10px 20px;
                min-width: 100px;
            }
            QTabBar::tab:selected {
                background: #F5F5F5;
                border-bottom-color: white; /* 선택된 탭 아래 선을 탭 영역과 같은 색으로 */
            }
        """)

        # 탭 목록 (화면 설계 계획서 기반)
        tabs_config = [
            ("단어 관리", "WordManager"),
            ("플래시카드", "Flashcard"),
            ("시험", "Exam"),
            ("통계", "Statistics"),
            ("설정", "Settings")
        ]

        # 탭 추가
        for title, name in tabs_config:
            # ⚠️ 다음 단계에서 PlaceholderTab 대신 실제 View 클래스가 들어갈 예정입니다.
            tab_content = PlaceholderTab(title) 
            self.tab_widget.addTab(tab_content, title)
            
        self.main_layout.addWidget(self.tab_widget)

    def _create_status_bar(self):
        """상태바를 구성합니다 (DB 상태 및 현재 시간 표시)."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # DB 상태 표시 라벨
        self.db_status_label = QLabel("DB: 연결 중...")
        self.db_status_label.setStyleSheet("padding: 0 5px;")
        self.status_bar.addWidget(self.db_status_label)

        # 현재 시간 표시 라벨
        self.time_label = QLabel()
        self.time_label.setStyleSheet("padding: 0 5px;")
        self.status_bar.addPermanentWidget(self.time_label)
        
        # 타이머를 설정하여 1초마다 시간 업데이트 (QTimer는 showEvent에서 시작)
        self._update_time()

    def _update_time(self):
        """상태바에 현재 시간을 업데이트합니다."""
        self.time_label.setText(QDateTime.currentDateTime().toString(Qt.DefaultLocaleShortDate))
        
    def _update_db_status(self):
        """MainWindow 초기화 시 전달받은 DB 상태를 상태바에 표시합니다."""
        if self.db_status:
            self.db_status_label.setText("DB: 연결됨 (SQLite3)")
            self.db_status_label.setStyleSheet("color: green; font-weight: bold; padding: 0 5px;")
        else:
            self.db_status_label.setText("DB: 연결 실패! (종료 권장)")
            self.db_status_label.setStyleSheet("color: red; font-weight: bold; padding: 0 5px;")
        
    def showEvent(self, event):
        """윈도우가 표시될 때 타이머를 시작합니다."""
        super().showEvent(event)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_time)
        self.timer.start(1000) # 1초마다 업데이트

    def closeEvent(self, event):
        """윈도우가 닫힐 때 타이머를 중지합니다."""
        if hasattr(self, 'timer'):
            self.timer.stop()
        
        # DB 연결 종료 (main.py에서 이미 처리했지만 안전을 위해 재확인)
        if self.db_status:
            db_connection.close()
            
        super().closeEvent(event)
