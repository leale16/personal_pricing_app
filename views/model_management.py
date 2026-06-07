# Управление моделью
import json
import logging
import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QGroupBox,
                             QDoubleSpinBox, QHeaderView, QMessageBox, QFileDialog,
                             QSpinBox, QComboBox, QFormLayout, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
import pandas as pd
import numpy as np

from models.pricing_model import PricingModel
from config_weights import INITIAL_WEIGHTS, BASE_PRICE, MIN_COEFFICIENT, MAX_COEFFICIENT

logger = logging.getLogger(__name__)

class ModelManagementWidget(QWidget):
    """Виджет управления моделью ценообразования"""
    
    model_updated = pyqtSignal(object)  # Сигнал об обновлении модели
    calculate_requested = pyqtSignal()   # Сигнал запроса расчета
    
    def __init__(self):
        super().__init__()
        self.pricing_model = PricingModel()
        self.customer_data = None
        self.init_ui()
        self.load_initial_weights()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Заголовок
        title_label = QLabel("Управление моделью ценообразования")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #4a3f59;
                padding: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # Группа параметров базовой цены
        self.create_price_settings(main_layout)
        
        # Группа управления факторами
        self.create_factors_table(main_layout)
        
        # Панель управления
        self.create_control_panel(main_layout)
        
        # Предпросмотр данных
        self.create_data_preview(main_layout)
    
    def create_price_settings(self, parent_layout):
        """Создание настроек базовой цены"""
        price_group = QGroupBox("Настройки базовой цены")
        price_group.setStyleSheet("""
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
        
        price_layout = QFormLayout()
        
        self.base_price_spin = QDoubleSpinBox()
        self.base_price_spin.setRange(1, 1000000)
        self.base_price_spin.setValue(BASE_PRICE)
        self.base_price_spin.setSuffix(" руб")
        self.base_price_spin.setSingleStep(1000)
        self.base_price_spin.valueChanged.connect(self.on_base_price_changed)
        
        self.min_coeff_spin = QDoubleSpinBox()
        self.min_coeff_spin.setRange(-1.0, 0)
        self.min_coeff_spin.setValue(MIN_COEFFICIENT)
        self.min_coeff_spin.setSingleStep(0.05)
        self.min_coeff_spin.valueChanged.connect(self.on_coeff_limits_changed)
        
        self.max_coeff_spin = QDoubleSpinBox()
        self.max_coeff_spin.setRange(0, 1.0)
        self.max_coeff_spin.setValue(MAX_COEFFICIENT)
        self.max_coeff_spin.setSingleStep(0.05)
        self.max_coeff_spin.valueChanged.connect(self.on_coeff_limits_changed)
        
        price_layout.addRow("Базовая цена товара:", self.base_price_spin)
        price_layout.addRow("Минимальный коэффициент (скидка):", self.min_coeff_spin)
        price_layout.addRow("Максимальный коэффициент (надбавка):", self.max_coeff_spin)
        
        price_group.setLayout(price_layout)
        parent_layout.addWidget(price_group)
    
    def create_factors_table(self, parent_layout):
        """Создание таблицы факторов"""
        factors_group = QGroupBox("Управление факторами ценообразования")
        factors_group.setStyleSheet("""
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
        
        factors_layout = QVBoxLayout()
        
        # Таблица факторов
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(6)
        self.table_widget.setHorizontalHeaderLabels([
            "Фактор", "Описание", "Вес", "Диапазон", "Направление", "Действие"
        ])
        
        # Настройка таблицы
        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        
        self.table_widget.setStyleSheet("""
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
        
        self.table_widget.setAlternatingRowColors(True)
        factors_layout.addWidget(self.table_widget)
        
        factors_group.setLayout(factors_layout)
        parent_layout.addWidget(factors_group)
    
    def create_control_panel(self, parent_layout):
        """Создание панели управления"""
        control_layout = QHBoxLayout()
        
        # Кнопка сброса
        self.reset_btn = QPushButton("Сбросить к значениям по умолчанию")
        self.reset_btn.clicked.connect(self.reset_to_default)
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #f0c4c0;
                color: #6b4548;
                padding: 10px 20px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #e8b4b0;
            }
        """)
        
        # Кнопка загрузки
        self.load_btn = QPushButton("Загрузить модель")
        self.load_btn.clicked.connect(self.load_model)
        self.load_btn.setStyleSheet("""
            QPushButton {
                background-color: #d4cae8;
                color: #453a55;
                padding: 10px 20px;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #c9bde0;
            }
        """)
        # Кнопка сохранения
        self.save_btn = QPushButton("Сохранить модель")
        self.save_btn.clicked.connect(self.save_model)
        self.save_btn.setStyleSheet("""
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
        """)
        
        # Кнопка расчета
        self.calc_btn = QPushButton("Рассчитать цены")
        self.calc_btn.clicked.connect(self.request_calculation)
        self.calc_btn.setStyleSheet("""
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
        """)
        
        control_layout.addWidget(self.reset_btn)
        control_layout.addStretch()
        control_layout.addWidget(self.load_btn)
        control_layout.addWidget(self.save_btn)
        control_layout.addWidget(self.calc_btn)
        
        parent_layout.addLayout(control_layout)
    
    def create_data_preview(self, parent_layout):
        """Создание предпросмотра данных"""
        preview_group = QGroupBox("Предпросмотр данных клиентов")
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
        
        self.data_info_label = QLabel("Данные не загружены. Перейдите на вкладку 'Загрузка данных'")
        self.data_info_label.setStyleSheet("padding: 10px; color: #8b86a0;")
        
        preview_layout.addWidget(self.data_info_label)
        preview_group.setLayout(preview_layout)
        parent_layout.addWidget(preview_group)
    
    def load_initial_weights(self):
        """Загрузка начальных весов в таблицу"""
        self.table_widget.setRowCount(len(INITIAL_WEIGHTS))
        
        for row, (factor, params) in enumerate(INITIAL_WEIGHTS.items()):
            # Название фактора
            factor_item = QTableWidgetItem(factor)
            factor_item.setFlags(factor_item.flags() & ~Qt.ItemIsEditable)
            self.table_widget.setItem(row, 0, factor_item)
            
            # Описание
            desc_item = QTableWidgetItem(params['description'])
            desc_item.setFlags(desc_item.flags() & ~Qt.ItemIsEditable)
            self.table_widget.setItem(row, 1, desc_item)
            
            # Вес (диапазон расширен для всех факторов конфига, напр. birthday_this_week = -0.15)
            weight_spin = QDoubleSpinBox()
            weight_spin.setRange(-0.2, 0.2)
            weight_spin.setSingleStep(0.01)
            weight_spin.setValue(params['weight'])
            weight_spin.setDecimals(3)
            weight_spin.valueChanged.connect(self.on_weight_changed)
            self.table_widget.setCellWidget(row, 2, weight_spin)
            
            # Диапазон
            range_str = f"{params['range'][0]} - {params['range'][1]}"
            range_item = QTableWidgetItem(range_str)
            range_item.setFlags(range_item.flags() & ~Qt.ItemIsEditable)
            self.table_widget.setItem(row, 3, range_item)
            
            # Направление
            direction_item = QTableWidgetItem(params['direction'])
            direction_item.setFlags(direction_item.flags() & ~Qt.ItemIsEditable)
            self.table_widget.setItem(row, 4, direction_item)
            
            # Кнопка тестирования
            test_btn = QPushButton("Тест")
            test_btn.clicked.connect(lambda checked, r=row: self.test_factor(r))
            self.table_widget.setCellWidget(row, 5, test_btn)
    
    def on_base_price_changed(self):
        """Обработка изменения базовой цены"""
        self.pricing_model.base_price = self.base_price_spin.value()
        self.model_updated.emit(self.pricing_model)
    
    def on_coeff_limits_changed(self):
        """Обработка изменения ограничений коэффициентов"""
        self.pricing_model.min_coefficient = self.min_coeff_spin.value()
        self.pricing_model.max_coefficient = self.max_coeff_spin.value()
        self.model_updated.emit(self.pricing_model)
    
    def on_weight_changed(self):
        """Обработка изменения весов"""
        new_weights = {}

        for row in range(self.table_widget.rowCount()):
            factor = self.table_widget.item(row, 0).text()
            weight_widget = self.table_widget.cellWidget(row, 2)

            if isinstance(weight_widget, QDoubleSpinBox):
                weight = weight_widget.value()

                if factor in INITIAL_WEIGHTS:
                    new_weights[factor] = INITIAL_WEIGHTS[factor].copy()
                    new_weights[factor]["weight"] = weight

        # Не затираем модель неполным словарём (например, пока таблица ещё строится)
        if len(new_weights) < len(INITIAL_WEIGHTS):
            merged = dict(self.pricing_model.get_weights())
            merged.update(new_weights)
            self.pricing_model.update_weights(merged)
        else:
            self.pricing_model.update_weights(new_weights)

        self.model_updated.emit(self.pricing_model)
    
    def test_factor(self, row):
        """Тестирование влияния фактора"""
        factor = self.table_widget.item(row, 0).text()
        weight_widget = self.table_widget.cellWidget(row, 2)
        
        if isinstance(weight_widget, QDoubleSpinBox):
            weight = weight_widget.value()
            direction = self.table_widget.item(row, 4).text()
            
            QMessageBox.information(
                self, 
                f"Тест фактора: {factor}",
                f"Текущий вес: {weight}\n"
                f"Направление: {'Скидка' if direction == 'negative' else 'Надбавка'}\n"
                f"Влияние: {abs(weight)*100:.1f}% от диапазона значений"
            )
    
    def reset_to_default(self):
        """Сброс к значениям по умолчанию"""
        reply = QMessageBox.question(
            self, 'Подтверждение сброса',
            'Вы уверены, что хотите сбросить все настройки к значениям по умолчанию?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Сброс базовой цены и границ коэффициентов
            self.base_price_spin.setValue(BASE_PRICE)
            self.min_coeff_spin.setValue(MIN_COEFFICIENT)
            self.max_coeff_spin.setValue(MAX_COEFFICIENT)
            
            # Сброс весов
            for row in range(self.table_widget.rowCount()):
                factor = self.table_widget.item(row, 0).text()
                weight_widget = self.table_widget.cellWidget(row, 2)
                
                if factor in INITIAL_WEIGHTS and isinstance(weight_widget, QDoubleSpinBox):
                    weight_widget.setValue(INITIAL_WEIGHTS[factor]['weight'])
            
            self.pricing_model = PricingModel()
            self.model_updated.emit(self.pricing_model)
            logger.info("Модель сброшена к значениям по умолчанию")
            QMessageBox.information(self, "Сброс выполнен", "Настройки сброшены к значениям по умолчанию")
    
    def save_model(self):
        """Сохранение текущей модели в JSON файл"""
        try:
            model_data = {
                'base_price': self.base_price_spin.value(),
                'min_coefficient': self.min_coeff_spin.value(),
                'max_coefficient': self.max_coeff_spin.value(),
                'weights': {}
            }
            
            for row in range(self.table_widget.rowCount()):
                factor = self.table_widget.item(row, 0).text()
                weight_widget = self.table_widget.cellWidget(row, 2)
                
                if isinstance(weight_widget, QDoubleSpinBox):
                    model_data['weights'][factor] = weight_widget.value()
            
            default_path = os.path.join('exports', 'model_config.json')
            os.makedirs('exports', exist_ok=True)
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить модель",
                default_path,
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(model_data, f, indent=2, ensure_ascii=False)
                logger.info("Модель сохранена в %s", file_path)
                QMessageBox.information(self, "Сохранение", f"Модель сохранена:\n{file_path}")
            
        except Exception as e:
            logger.exception("Ошибка сохранения модели")
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить модель: {str(e)}")
    
    def load_model(self):
        """Загрузка модели из JSON файла"""
        try:
            default_path = os.path.join('exports', 'model_config.json')
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Загрузить модель",
                'exports' if os.path.exists('exports') else '',
                "JSON Files (*.json);;All Files (*)"
            )
            
            if not file_path:
                return
            
            with open(file_path, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            # Применяем загруженные параметры
            self.base_price_spin.setValue(model_data.get('base_price', BASE_PRICE))
            self.min_coeff_spin.setValue(model_data.get('min_coefficient', MIN_COEFFICIENT))
            self.max_coeff_spin.setValue(model_data.get('max_coefficient', MAX_COEFFICIENT))
            
            weights_data = model_data.get('weights', {})
            for row in range(self.table_widget.rowCount()):
                factor = self.table_widget.item(row, 0).text()
                weight_widget = self.table_widget.cellWidget(row, 2)
                if factor in weights_data and isinstance(weight_widget, QDoubleSpinBox):
                    weight_widget.setValue(weights_data[factor])
            
            # Обновляем модель
            self.on_base_price_changed()
            self.on_coeff_limits_changed()
            self.on_weight_changed()
            
            logger.info("Модель загружена из %s", file_path)
            QMessageBox.information(self, "Загрузка", f"Модель загружена:\n{file_path}")
            
        except Exception as e:
            logger.exception("Ошибка загрузки модели")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить модель: {str(e)}")
    
    def request_calculation(self):
        """Запрос расчета цен"""
        if self.customer_data is None or self.customer_data.empty:
            logger.warning("Запрос расчёта при отсутствии данных")
            QMessageBox.warning(
                self, 
                "Нет данных", 
                "Пожалуйста, сначала загрузите данные клиентов на вкладке 'Загрузка данных'"
            )
            return
        
        logger.info("Запрос расчёта цен для %d клиентов", len(self.customer_data))
        self.calculate_requested.emit()
    
    def update_data_preview(self, data):
        """Обновление предпросмотра данных"""
        self.customer_data = data
        
        if data is not None and not data.empty:
            info_text = f"Загружено {len(data)} клиентов\n"
            info_text += f"Статистика:\n"
            info_text += f"   • Средний возраст: {data['age'].mean():.1f} лет\n"
            info_text += f"   • Средний чек: {data['avg_purchase_value'].mean():,.2f} руб\n".replace(",", " ")
            info_text += f"   • Частота покупок: {data['purchase_frequency'].mean():.1f} раз/мес (среднее)\n"
            info_text += f"   • Доля с ДР на неделе: {data['birthday_this_week'].sum()} чел."
            
            self.data_info_label.setText(info_text)
            self.data_info_label.setStyleSheet("padding: 10px; color: #5a7a62;")