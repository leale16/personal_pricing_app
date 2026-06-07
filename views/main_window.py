# Главное окно
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QStackedWidget,
                             QLabel, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from views.model_management import ModelManagementWidget
from views.data_loading import DataLoadingWidget
from views.results_view import ResultsWidget

class MainWindow(QMainWindow):
    """Главное окно приложения с навигацией"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Система персонального ценообразования")
        self.setGeometry(100, 100, 1200, 700)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Создаем верхнюю панель навигации
        self.create_navigation_bar(main_layout)
        
        # Создаем разделитель
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Plain)
        separator.setMaximumHeight(2)
        separator.setStyleSheet("QFrame { background-color: #e0d4ea; border: none; max-height: 2px; }")
        main_layout.addWidget(separator)
        
        # Создаем стек виджетов для переключения экранов
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        # Создаем и добавляем виджеты экранов
        self.model_widget = ModelManagementWidget()
        self.data_widget = DataLoadingWidget()
        self.results_widget = ResultsWidget()

        self.stacked_widget.addWidget(self.model_widget)
        self.stacked_widget.addWidget(self.data_widget)
        self.stacked_widget.addWidget(self.results_widget)
        
        # Связываем сигналы между виджетами
        self.setup_connections()
        
        # Показываем первый экран
        self.show_model_management()
    
    def create_navigation_bar(self, parent_layout):
        """Создание панели навигации"""
        nav_widget = QWidget()
        nav_widget.setMaximumHeight(80)
        nav_widget.setStyleSheet("""
            QWidget {
                background-color: #e4d9ef;
            }
            QPushButton {
                background-color: transparent;
                color: #4a3f59;
                border: none;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #efe6f7;
            }
            QPushButton:pressed {
                background-color: #e0d4f0;
            }
            QPushButton.active {
                background-color: #f5dce8;
                border-bottom: 3px solid #e8b8c8;
            }
            QLabel {
                color: #4a3f59;
                font-size: 22px;
                font-weight: bold;
            }
        """)
        
        nav_layout = QHBoxLayout(nav_widget)
        nav_layout.setContentsMargins(20, 10, 20, 10)
        nav_layout.setSpacing(20)
        
        # Заголовок приложения
        title_label = QLabel("Персональное ценообразование")
        title_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        nav_layout.addWidget(title_label)
        
        # Растягивающийся спейсер
        nav_layout.addStretch()
        
        # Кнопки навигации
        self.btn_model = QPushButton("Управление моделью")
        self.btn_model.setProperty('active', True)
        self.btn_model.clicked.connect(self.show_model_management)
        
        self.btn_data = QPushButton("Загрузка данных")
        self.btn_data.clicked.connect(self.show_data_loading)
        
        self.btn_results = QPushButton("Результаты")
        self.btn_results.clicked.connect(self.show_results)

        nav_layout.addWidget(self.btn_model)
        nav_layout.addWidget(self.btn_data)
        nav_layout.addWidget(self.btn_results)
        
        parent_layout.addWidget(nav_widget)
    
    def setup_connections(self):
        """Настройка связей между виджетами"""
        # Когда данные загружаются, обновляем виджет модели
        self.data_widget.data_loaded.connect(self.model_widget.update_data_preview)
        
        # Когда модель обновляется, передаем данные в виджет результатов
        self.model_widget.model_updated.connect(self.results_widget.update_model)
        
        # Когда нужно рассчитать цены
        self.model_widget.calculate_requested.connect(self.results_widget.calculate_prices)
        
        # Когда данные загружены, передаем их в виджет результатов
        self.data_widget.data_loaded.connect(self.results_widget.update_data)

        # Сигнал model_updated при сборке UI модели ещё не был подключён — передаём текущую модель явно
        self.results_widget.update_model(self.model_widget.pricing_model)

    def show_model_management(self):
        """Показать экран управления моделью"""
        self.stacked_widget.setCurrentWidget(self.model_widget)
        self.update_navigation_buttons(self.btn_model)
    
    def show_data_loading(self):
        """Показать экран загрузки данных"""
        self.stacked_widget.setCurrentWidget(self.data_widget)
        self.update_navigation_buttons(self.btn_data)
    
    def show_results(self):
        """Показать экран результатов"""
        # Всегда актуальная ссылка на модель из вкладки настроек (на случай пропущенного сигнала)
        self.results_widget.update_model(self.model_widget.pricing_model)
        self.stacked_widget.setCurrentWidget(self.results_widget)
        self.update_navigation_buttons(self.btn_results)

    def update_navigation_buttons(self, active_button):
        """Обновление состояния кнопок навигации"""
        buttons = [self.btn_model, self.btn_data, self.btn_results]
        
        for btn in buttons:
            if btn == active_button:
                btn.setProperty('active', True)
            else:
                btn.setProperty('active', False)
            btn.style().polish(btn)