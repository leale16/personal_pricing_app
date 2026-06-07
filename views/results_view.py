# Просмотр результатов
# views/results_view.py
import logging
import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QGroupBox,
                             QHeaderView, QMessageBox, QFileDialog, QComboBox,
                             QScrollArea, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor
import pandas as pd

from models.data_handler import DataHandler
from views.charts import PriceDistributionChart

logger = logging.getLogger(__name__)

class ResultsWidget(QWidget):
    """Виджет отображения результатов расчета"""
    
    def __init__(self):
        super().__init__()
        self.pricing_model = None
        self.customer_data = None
        self.results_data = None
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: #f5f0f8; border: none; }")

        inner = QWidget()
        inner.setMinimumWidth(520)
        inner.setStyleSheet("background-color: #f5f0f8;")
        main_layout = QVBoxLayout(inner)
        main_layout.setContentsMargins(20, 20, 20, 24)
        main_layout.setSpacing(15)

        title_label = QLabel("Результаты расчёта персональных цен")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #4a3f59;
                padding: 10px;
            }
        """)
        main_layout.addWidget(title_label)

        self.create_control_panel(main_layout)
        self.create_results_table(main_layout)
        self.create_visualization_group(main_layout)
        self.create_stats_panel(main_layout)

        main_layout.addStretch(0)

        scroll.setWidget(inner)
        root.addWidget(scroll)
    
    def create_control_panel(self, parent_layout):
        """Создание панели управления"""
        control_layout = QHBoxLayout()
        
        self.status_label = QLabel("Для расчёта загрузите данные и настройте модель")
        self.status_label.setStyleSheet("color: #b89a7a; font-weight: bold;")
        
        self.calculate_btn = QPushButton("Рассчитать цены")
        self.calculate_btn.clicked.connect(self.calculate_prices)
        self.calculate_btn.setEnabled(False)
        self.calculate_btn.setStyleSheet("""
            QPushButton {
                background-color: #cbb9e0;
                color: #3d3550;
                padding: 10px 20px;
                font-weight: bold;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #bfb0d4;
            }
            QPushButton:disabled {
                background-color: #e8e2f0;
                color: #9a92a8;
            }
        """)
        
        self.export_btn = QPushButton("Экспорт в CSV")
        self.export_btn.clicked.connect(self.export_results)
        self.export_btn.setEnabled(False)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #c5dbce;
                color: #335040;
                padding: 10px 20px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #b5d1be;
            }
            QPushButton:disabled {
                background-color: #e8e2f0;
                color: #9a92a8;
            }
        """)
        
        control_layout.addWidget(self.status_label)
        control_layout.addStretch()
        control_layout.addWidget(self.calculate_btn)
        control_layout.addWidget(self.export_btn)
        
        parent_layout.addLayout(control_layout)
    
    def create_results_table(self, parent_layout):
        """Создание таблицы результатов"""
        table_group = QGroupBox("Результаты расчета")
        table_group.setStyleSheet("""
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
        
        table_layout = QVBoxLayout()
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(6)
        self.results_table.setHorizontalHeaderLabels([
            "ID клиента", "Имя", "Базовая цена", "Коэффициент", "Итоговая цена", "Статус"
        ])
        
        # Настройка таблицы
        header = self.results_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        
        self.results_table.setStyleSheet("""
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
        
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setMinimumHeight(300)
        
        table_layout.addWidget(self.results_table)
        table_group.setLayout(table_layout)
        parent_layout.addWidget(table_group)
    
    def create_visualization_group(self, parent_layout):
        """Создание группы визуализации"""
        viz_group = QGroupBox("Визуализация результатов")
        viz_group.setStyleSheet("""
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
        
        viz_layout = QVBoxLayout()
        self.price_chart = PriceDistributionChart()
        viz_layout.addWidget(self.price_chart)
        viz_group.setLayout(viz_layout)
        parent_layout.addWidget(viz_group)
    
    def create_stats_panel(self, parent_layout):
        """Создание панели статистики"""
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet("""
            QLabel {
                background-color: #f3eef8;
                padding: 15px;
                border-radius: 10px;
                border: 1px solid #e0d4ea;
                color: #5c5670;
                font-size: 14px;
            }
        """)
        self.stats_label.setWordWrap(True)
        parent_layout.addWidget(self.stats_label)
    
    def update_model(self, model):
        """Обновление модели ценообразования"""
        self.pricing_model = model
        self.check_calculation_readiness()
    
    def update_data(self, data):
        """Обновление данных клиентов"""
        self.customer_data = data
        self.check_calculation_readiness()
    
    def check_calculation_readiness(self):
        """Проверка готовности к расчету"""
        if self.pricing_model and self.customer_data is not None:
            self.status_label.setText("Готов к расчёту")
            self.status_label.setStyleSheet("color: #5a7a62; font-weight: bold;")
            self.calculate_btn.setEnabled(True)
        else:
            if self.pricing_model is None:
                self.status_label.setText("Настройте модель ценообразования")
            elif self.customer_data is None:
                self.status_label.setText("Загрузите данные клиентов")
            self.status_label.setStyleSheet("color: #b89a7a; font-weight: bold;")
            self.calculate_btn.setEnabled(False)
    
    def calculate_prices(self):
        """Расчет персональных цен"""
        if not self.pricing_model or self.customer_data is None:
            return
        
        try:
            # Создаем обработчик данных
            data_handler = DataHandler()
            data_handler.data = self.customer_data
            
            # Валидация данных перед расчётом
            is_valid, error_msg = data_handler.validate_for_pricing()
            if not is_valid:
                logger.warning("Валидация данных не пройдена: %s", error_msg)
                QMessageBox.warning(
                    self,
                    "Ошибка валидации данных",
                    error_msg
                )
                return
            
            # Рассчитываем цены
            self.results_data = data_handler.calculate_all_prices(self.pricing_model)
            
            # Обновляем таблицу
            self.update_results_table()
            
            # Обновляем визуализацию
            self.update_visualization()
            
            # Обновляем статистику
            self.update_statistics()
            
            # Активируем кнопку экспорта
            self.export_btn.setEnabled(True)
            
            self.status_label.setText("Расчёт завершён успешно")
            self.status_label.setStyleSheet("color: #5a7a62; font-weight: bold;")
            logger.info("Расчёт цен завершён успешно: %d клиентов", len(self.results_data))
            
        except Exception as e:
            logger.exception("Ошибка расчёта цен")
            QMessageBox.critical(
                self,
                "Ошибка расчета",
                f"Не удалось рассчитать цены: {str(e)}"
            )
    
    def update_results_table(self):
        """Обновление таблицы результатов"""
        if self.results_data is None:
            return
        
        self.results_table.setRowCount(len(self.results_data))
        
        for row in range(len(self.results_data)):
            result = self.results_data.iloc[row]
            
            # ID клиента
            self.results_table.setItem(row, 0, 
                QTableWidgetItem(str(result['customer_id'])))
            
            # Имя
            self.results_table.setItem(row, 1, 
                QTableWidgetItem(str(result['customer_name'])))
            
            # Базовая цена
            base_price_item = QTableWidgetItem(f"{result['base_price']:,.0f} руб".replace(",", " "))
            base_price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.results_table.setItem(row, 2, base_price_item)
            
            # Коэффициент
            coeff = result['coefficient']
            coeff_item = QTableWidgetItem(f"{coeff:+.2%}")
            coeff_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            # Цвет в зависимости от коэффициента
            if coeff < 0:
                coeff_item.setForeground(QColor(122, 158, 132))
            elif coeff > 0:
                coeff_item.setForeground(QColor(201, 139, 139))
            
            self.results_table.setItem(row, 3, coeff_item)
            
            # Итоговая цена
            price_item = QTableWidgetItem(f"{result['final_price']:,.0f} руб".replace(",", " "))
            price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            # Подсветка цен
            if result['final_price'] < result['base_price']:
                price_item.setBackground(QColor(234, 244, 236))
            elif result['final_price'] > result['base_price']:
                price_item.setBackground(QColor(252, 236, 236))
            
            self.results_table.setItem(row, 4, price_item)
            
            # Статус
            status = "Скидка" if coeff < 0 else "Надбавка" if coeff > 0 else "Без изменений"
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if coeff < 0:
                status_item.setForeground(QColor(122, 158, 132))
            elif coeff > 0:
                status_item.setForeground(QColor(201, 139, 139))
            
            self.results_table.setItem(row, 5, status_item)
    
    def update_visualization(self):
        """Обновление визуализации"""
        if self.results_data is None:
            return
        
        prices = self.results_data['final_price'].values
        base_price = self.results_data['base_price'].iloc[0]
        self.price_chart.update_chart(prices, base_price)
    
    def update_statistics(self):
        """Обновление статистики"""
        if self.results_data is None:
            return
        
        total_clients = len(self.results_data)
        discounts = len(self.results_data[self.results_data['coefficient'] < 0])
        premiums = len(self.results_data[self.results_data['coefficient'] > 0])
        no_change = len(self.results_data[self.results_data['coefficient'] == 0])
        
        avg_coeff = self.results_data['coefficient'].mean()
        avg_price = self.results_data['final_price'].mean()
        min_price = self.results_data['final_price'].min()
        max_price = self.results_data['final_price'].max()
        
        stats_text = f"Статистика расчёта:\n"
        stats_text += f"   • Всего клиентов: {total_clients}\n"
        stats_text += f"   • Со скидкой: {discounts} ({discounts/total_clients*100:.1f}%)\n"
        stats_text += f"   • С надбавкой: {premiums} ({premiums/total_clients*100:.1f}%)\n"
        stats_text += f"   • Без изменений: {no_change} ({no_change/total_clients*100:.1f}%)\n"
        stats_text += f"   • Средний коэффициент: {avg_coeff:+.2%}\n"
        stats_text += f"   • Средняя цена: {avg_price:,.0f} руб\n"
        stats_text += f"   • Диапазон цен: {min_price:,.0f} - {max_price:,.0f} руб"
        
        self.stats_label.setText(stats_text)
    
    def export_results(self):
        """Экспорт результатов в CSV"""
        if self.results_data is None:
            return
        
        default_path = os.path.join('exports', 'персональные_цены.csv')
        os.makedirs('exports', exist_ok=True)
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить результаты",
            default_path,
            "CSV Files (*.csv)"
        )
        
        if file_path:
            try:
                self.results_data.to_csv(file_path, index=False, encoding='utf-8-sig')
                logger.info("Результаты экспортированы в %s", file_path)
                QMessageBox.information(
                    self,
                    "Экспорт завершен",
                    f"Результаты успешно экспортированы в файл:\n{file_path}"
                )
            except Exception as e:
                logger.exception("Ошибка экспорта результатов в %s", file_path)
                QMessageBox.critical(
                    self,
                    "Ошибка экспорта",
                    f"Не удалось экспортировать результаты: {str(e)}"
                )