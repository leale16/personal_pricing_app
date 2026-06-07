# Загрузка данных
# views/data_loading.py
import logging
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QFileDialog, QMessageBox, QGroupBox,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QSpinBox, QProgressBar)
from PyQt5.QtCore import Qt, pyqtSignal, QThread
import pandas as pd
import os

from utils.data_generator import CustomerDataGenerator

logger = logging.getLogger(__name__)

class DataLoadingThread(QThread):
    """Поток для генерации данных"""
    progress = pyqtSignal(int)
    finished = pyqtSignal(pd.DataFrame, str)  # DataFrame и имя файла (или None)
    error = pyqtSignal(str)
    
    def __init__(self, n_customers, seed=None):
        super().__init__()
        self.n_customers = n_customers
        self.seed = seed  # None — новый набор данных при каждой генерации
        self.save_requested = False  # По умолчанию не сохраняем
        self.custom_filename = None  # Кастомное имя файла, если нужно
    
    def set_save_options(self, save_requested, filename=None):
        """Настройка параметров сохранения"""
        self.save_requested = save_requested
        self.custom_filename = filename
    
    def run(self):
        try:
            generator = CustomerDataGenerator(seed=self.seed)
            self.progress.emit(30)
            
            # Генерируем данные (всегда)
            df = generator.generate_customers(self.n_customers)
            self.progress.emit(70)
            
            filename = None
            
            # Сохраняем ТОЛЬКО если пользователь согласился
            if self.save_requested:
                if self.custom_filename:
                    filename = self.custom_filename
                else:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"generated_{self.n_customers}_{timestamp}.csv"
                
                df.to_csv(filename, index=False, encoding='utf-8-sig')
                self.progress.emit(90)
            else:
                self.progress.emit(90)
            
            self.finished.emit(df, filename)
            self.progress.emit(100)
            logger.info("Сгенерировано %d клиентов", len(df))
            
        except Exception as e:
            logger.exception("Ошибка генерации данных")
            self.error.emit(str(e))
            
class DataLoadingWidget(QWidget):
    """Виджет загрузки данных"""
    
    data_loaded = pyqtSignal(pd.DataFrame)  # Сигнал о загрузке данных
    
    def __init__(self):
        super().__init__()
        self.current_data = None
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Заголовок
        title_label = QLabel("Загрузка данных клиентов")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #4a3f59;
                padding: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # Группа загрузки из файла
        self.create_file_loading_group(main_layout)
        
        # Группа генерации данных
        self.create_generation_group(main_layout)
        
        # Предпросмотр данных
        self.create_preview_table(main_layout)
        
        # Информационная панель
        self.create_info_panel(main_layout)
    
    def create_file_loading_group(self, parent_layout):
        """Создание группы загрузки из файла"""
        file_group = QGroupBox("Загрузка из CSV файла")
        file_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #e0d4ea;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #fefcff;
                color: #5c5670;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px 0 6px;
                color: #6b6080;
            }
        """)
        
        file_layout = QVBoxLayout()
        
        # Описание
        desc_label = QLabel(
            "Загрузите файл CSV с данными клиентов. Обязательные поля:\n"
            "customer_id, customer_name, age, purchase_frequency, avg_purchase_value, "
            "return_rate. Желательно также: days_since_last_purchase, birthday_this_week, "
            "loyalty_card, gender, city, интересы, total_purchases, customer_lifetime_days. "
            "Столбец reference_price_coefficient (если есть) можно включить в CSV для справки."
        )
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #8b86a0; padding: 5px;")
        file_layout.addWidget(desc_label)
        
        # Кнопка загрузки
        btn_layout = QHBoxLayout()
        
        self.load_btn = QPushButton("Выбрать CSV файл")
        self.load_btn.clicked.connect(self.load_csv_file)
        self.load_btn.setStyleSheet("""
            QPushButton {
                background-color: #cbb9e0;
                color: #3d3550;
                padding: 12px 24px;
                font-size: 14px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #bfb0d4;
            }
        """)
        
        self.example_btn = QPushButton("Скачать пример файла")
        self.example_btn.clicked.connect(self.download_example)
        self.example_btn.setStyleSheet("""
            QPushButton {
                background-color: #d4cae8;
                color: #453a55;
                padding: 12px 24px;
                font-size: 14px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #c9bde0;
            }
        """)
        
        btn_layout.addWidget(self.load_btn)
        btn_layout.addWidget(self.example_btn)
        btn_layout.addStretch()
        
        file_layout.addLayout(btn_layout)
        
        # Путь к файлу
        self.file_path_label = QLabel("Файл не выбран")
        self.file_path_label.setStyleSheet("""
            QLabel {
                background-color: #f3eef8;
                padding: 8px;
                border-radius: 8px;
                border: 1px solid #e0d4ea;
                color: #5c5670;
            }
        """)
        file_layout.addWidget(self.file_path_label)
        
        file_group.setLayout(file_layout)
        parent_layout.addWidget(file_group)
    
    def create_generation_group(self, parent_layout):
        """Создание группы генерации данных"""
        gen_group = QGroupBox("Генерация синтетических данных")
        gen_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #e0d4ea;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #fefcff;
                color: #5c5670;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px 0 6px;
                color: #6b6080;
            }
        """)
        
        gen_layout = QVBoxLayout()
        
        # Описание
        desc_label = QLabel(
            "Сгенерируйте синтетические данные для тестирования системы. "
            "Будет создан набор клиентов со случайными характеристиками."
        )
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #8b86a0; padding: 5px;")
        gen_layout.addWidget(desc_label)
        
        # Настройки генерации
        settings_layout = QHBoxLayout()
        
        settings_layout.addWidget(QLabel("Количество клиентов:"))
        
        self.customer_count = QSpinBox()
        self.customer_count.setRange(10, 10000)
        self.customer_count.setValue(100)
        self.customer_count.setSuffix(" чел.")
        settings_layout.addWidget(self.customer_count)
        
        settings_layout.addStretch()
        
        # Кнопка генерации
        self.generate_btn = QPushButton("Сгенерировать данные")
        self.generate_btn.clicked.connect(self.generate_data)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #c5dbce;
                color: #335040;
                padding: 12px 24px;
                font-size: 14px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #b5d1be;
            }
        """)
        settings_layout.addWidget(self.generate_btn)
        
        gen_layout.addLayout(settings_layout)
        
        # Прогресс - бар
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #dcd0ea;
                border-radius: 8px;
                text-align: center;
                height: 20px;
                background-color: #fefcff;
            }
            QProgressBar::chunk {
                background-color: #cbb9e0;
                border-radius: 6px;
            }
        """)
        gen_layout.addWidget(self.progress_bar)
        
        gen_group.setLayout(gen_layout)
        parent_layout.addWidget(gen_group)
    
    def create_preview_table(self, parent_layout):
        """Создание таблицы предпросмотра"""
        preview_group = QGroupBox("Предпросмотр данных")
        preview_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #e0d4ea;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #fefcff;
                color: #5c5670;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px 0 6px;
                color: #6b6080;
            }
        """)
        
        preview_layout = QVBoxLayout()
        
        self.preview_table = QTableWidget()
        self.preview_table.setColumnCount(8)
        self.preview_table.setHorizontalHeaderLabels([
            "ID", "Имя", "Возраст", "Частота", "Ср. чек", "Возвраты", "ДР", "Карта"
        ])
        
        # Настройка таблицы
        header = self.preview_table.horizontalHeader()
        for i in range(8):
            header.setSectionResizeMode(i, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        
        self.preview_table.setStyleSheet("""
            QTableWidget {
                background-color: #fefcff;
                alternate-background-color: #f8f4fc;
                gridline-color: #e8dff2;
                color: #5c5670;
            }
            QHeaderView::section {
                background-color: #ddd0ef;
                color: #453a55;
                padding: 8px;
                border: 1px solid #d0c4e4;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 6px;
            }
        """)
        
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setMaximumHeight(200)
        
        preview_layout.addWidget(self.preview_table)
        preview_group.setLayout(preview_layout)
        parent_layout.addWidget(preview_group)
    
    def create_info_panel(self, parent_layout):
        """Создание информационной панели"""
        self.info_label = QLabel("Готов к загрузке данных")
        self.info_label.setStyleSheet("""
            QLabel {
                background-color: #f3eef8;
                padding: 15px;
                border-radius: 10px;
                border: 1px solid #e0d4ea;
                color: #5c5670;
                font-size: 14px;
            }
        """)
        self.info_label.setWordWrap(True)
        parent_layout.addWidget(self.info_label)
    
    def load_csv_file(self):
        """Загрузка CSV файла"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите CSV файл",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.file_path_label.setText(f"Файл: {file_path}")
            
            try:
                # Загрузка данных
                data = pd.read_csv(file_path, encoding='utf-8-sig')
                
                # Проверка обязательных полей
                required_fields = ['customer_id', 'age', 'purchase_frequency', 
                                  'avg_purchase_value', 'return_rate']
                
                missing_fields = [field for field in required_fields 
                                 if field not in data.columns]
                
                if missing_fields:
                    logger.warning("Загрузка CSV: отсутствуют поля %s", missing_fields)
                    QMessageBox.warning(
                        self,
                        "Ошибка формата",
                        f"В файле отсутствуют обязательные поля: {', '.join(missing_fields)}"
                    )
                    return
                
                # Обновление данных
                self.current_data = data
                self.update_preview(data)
                self.data_loaded.emit(data)
                logger.info("Загружено %d клиентов из %s", len(data), file_path)
                
                # Обновление информации
                self.info_label.setText(
                    f"Успешно загружено {len(data)} клиентов\n"
                    f"Поля: {', '.join(data.columns.tolist()[:8])}..."
                )
                self.info_label.setStyleSheet("""
                    QLabel {
                        background-color: #e8f2ea;
                        padding: 15px;
                        border-radius: 10px;
                        border: 1px solid #b8d9c4;
                        color: #4a6b55;
                        font-size: 14px;
                    }
                """)
                
            except Exception as e:
                logger.exception("Ошибка загрузки файла %s", file_path)
                QMessageBox.critical(
                    self,
                    "Ошибка загрузки",
                    f"Не удалось загрузить файл: {str(e)}"
                )
                self.file_path_label.setText("Ошибка загрузки файла")
    
    def download_example(self):
        """Скачивание примера CSV файла"""
        try:
            # Генерация примера
            generator = CustomerDataGenerator()
            example_data = generator.generate_customers(10)
            
            # Сохранение
            save_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить пример CSV",
                "пример_клиентов.csv",
                "CSV Files (*.csv)"
            )
            
            if save_path:
                example_data.to_csv(save_path, index=False, encoding='utf-8-sig')
                logger.info("Пример CSV сохранён: %s", save_path)
                QMessageBox.information(
                    self,
                    "Пример сохранен",
                    f"Пример CSV файла сохранен: {save_path}"
                )
                
        except Exception as e:
            logger.exception("Ошибка создания примера CSV")
            QMessageBox.critical(
                self,
                "Ошибка",
                f"Не удалось создать пример: {str(e)}"
            )
    
    def on_generation_error(self, error_msg):
        """Обработка ошибки генерации"""
        logger.error("Ошибка генерации данных: %s", error_msg)
        self.generate_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        QMessageBox.critical(
            self,
            "Ошибка генерации",
            f"Не удалось сгенерировать данные: {error_msg}"
        )
    
    def update_preview(self, data):
        """Обновление предпросмотра данных"""
        # Ограничиваем количество строк для предпросмотра
        preview_data = data.head(10)
        
        self.preview_table.setRowCount(len(preview_data))
        
        for row in range(len(preview_data)):
            # ID
            self.preview_table.setItem(row, 0, 
                QTableWidgetItem(str(preview_data.iloc[row]['customer_id'])))
            
            # Имя
            self.preview_table.setItem(row, 1, 
                QTableWidgetItem(str(preview_data.iloc[row].get('customer_name', 'N/A'))))
            
            # Возраст
            self.preview_table.setItem(row, 2, 
                QTableWidgetItem(str(preview_data.iloc[row]['age'])))
            
            # Частота покупок (целое число раз в месяц)
            freq = preview_data.iloc[row]['purchase_frequency']
            self.preview_table.setItem(row, 3, 
                QTableWidgetItem(str(int(freq)) if pd.notna(freq) else "—"))
            
            # Средний чек (руб. с копейками)
            avg_val = preview_data.iloc[row]['avg_purchase_value']
            self.preview_table.setItem(row, 4, 
                QTableWidgetItem(f"{float(avg_val):,.2f} руб".replace(",", " ")))
            
            # Возвраты
            return_rate = preview_data.iloc[row]['return_rate']
            self.preview_table.setItem(row, 5, 
                QTableWidgetItem(f"{return_rate*100:.1f}%"))
            
            # День рождения
            birthday = preview_data.iloc[row].get('birthday_this_week', 0)
            self.preview_table.setItem(row, 6, 
                QTableWidgetItem("Да" if birthday else "Нет"))
            
            # Карта лояльности
            loyalty = preview_data.iloc[row].get('loyalty_card', 0)
            self.preview_table.setItem(row, 7, 
                QTableWidgetItem("Да" if loyalty else "Нет"))
            
    def generate_data(self):
        """Генерация синтетических данных"""
        self.generate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # Создаем и запускаем поток
        self.thread = DataLoadingThread(self.customer_count.value())
        self.thread.progress.connect(self.progress_bar.setValue)
        self.thread.finished.connect(self.on_generation_finished)
        self.thread.error.connect(self.on_generation_error)
        self.thread.start()

    def on_generation_finished(self, data):
        """Обработка завершения генерации"""
        self.current_data = data
        self.update_preview(data)
        self.data_loaded.emit(data)
        
        # Предлагаем сохранить в файл
        self.offer_save_generated_data(data)
        
        self.generate_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        # Обновление информации
        info_msg = (
            f"Сгенерировано {len(data)} клиентов\n"
            f"Статистика: возраст {data['age'].mean():.1f}±{data['age'].std():.1f} лет, "
            f"ср. чек {data['avg_purchase_value'].mean():,.2f} руб\n"
            f"Данные в памяти — при необходимости сохраните в файл."
        )
        self.info_label.setText(info_msg.replace(",", " "))
        self.info_label.setStyleSheet("""
            QLabel {
                background-color: #faf0e8;
                padding: 15px;
                border-radius: 10px;
                border: 1px solid #e8d4c8;
                color: #7a6558;
                font-size: 14px;
            }
        """)

    def offer_save_generated_data(self, data):
        """Предложение сохранить сгенерированные данные"""
        from PyQt5.QtWidgets import QMessageBox
        
        reply = QMessageBox.question(
            self,
            "Сохранить данные?",
            f"Сохранить сгенерированные данные ({len(data)} клиентов) в CSV файл?\n\n"
            "Это позволит использовать их в будущем без повторной генерации.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.save_generated_data(data)

    def save_generated_data(self, data):
        """Сохранение сгенерированных данных в CSV"""
        from PyQt5.QtWidgets import QFileDialog
        from datetime import datetime
        
        # Предлагаем имя файла по умолчанию
        default_name = f"customers_{len(data)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить сгенерированные данные",
            default_name,
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                # Сохраняем данные
                data.to_csv(file_path, index=False, encoding='utf-8-sig')
                logger.info("Сгенерированные данные сохранены в %s (%d клиентов)", file_path, len(data))
                
                # Обновляем информацию
                self.info_label.setText(
                    f"Данные сохранены в файл: {file_path}\n"
                    f"Сохранено записей: {len(data)}"
                )
                self.info_label.setStyleSheet("""
                    QLabel {
                        background-color: #e8f2ea;
                        padding: 15px;
                        border-radius: 10px;
                        border: 1px solid #b8d9c4;
                        color: #4a6b55;
                        font-size: 14px;
                    }
                """)
                
                # Обновляем путь к файлу
                self.file_path_label.setText(f"Файл: {file_path}")
                
            except Exception as e:
                logger.exception("Ошибка сохранения сгенерированных данных в %s", file_path)
                QMessageBox.critical(
                    self,
                    "Ошибка сохранения",
                    f"Не удалось сохранить данные: {str(e)}"
                )    