# Работа с данными
import logging
import pandas as pd
import numpy as np
from datetime import datetime
import json

logger = logging.getLogger(__name__)

# Числовые поля для валидации перед расчётом (тип и диапазон)
NUMERIC_FIELDS = {
    'age': (18, 120),
    'purchase_frequency': (0, 100),
    'avg_purchase_value': (0, 1e9),
    'return_rate': (0, 1),
    'days_since_last_purchase': (0, 10000),
    'birthday_this_week': (0, 1),
    'loyalty_card': (0, 1),
    'total_purchases': (1, 500),
    'customer_lifetime_days': (0, 100000),
    'interest_electronics': (0, 1),
    'interest_clothing': (0, 1),
    'interest_home': (0, 1),
    'reference_price_coefficient': (-0.25, 0.25),
}

class DataHandler:
    REQUIRED_FIELDS = ['customer_id', 'age', 'purchase_frequency', 'avg_purchase_value', 'return_rate']

    def __init__(self):
        self.data = None

    def load_csv(self, filepath):
        """Загрузка данных из CSV файла"""
        try:
            self.data = pd.read_csv(filepath, encoding='utf-8-sig')
            # Проверка обязательных полей (как в data_loading)
            missing_fields = [f for f in self.REQUIRED_FIELDS if f not in self.data.columns]
            if missing_fields:
                self.data = None
                logger.warning("Загрузка CSV: отсутствуют поля %s", missing_fields)
                return False, f"В файле отсутствуют обязательные поля: {', '.join(missing_fields)}"
            logger.info("Загружено %d записей из %s", len(self.data), filepath)
            return True, "Данные успешно загружены"
        except Exception as e:
            logger.exception("Ошибка загрузки CSV %s", filepath)
            return False, f"Ошибка загрузки: {str(e)}"
    
    def validate_for_pricing(self):
        """
        Валидация данных перед расчётом цен.
        Возвращает (True, None) при успехе или (False, сообщение_об_ошибке).
        """
        if self.data is None or self.data.empty:
            return False, "Нет данных для расчёта"
        
        # Проверка обязательных полей
        missing = [f for f in self.REQUIRED_FIELDS if f not in self.data.columns]
        if missing:
            return False, f"Отсутствуют обязательные поля: {', '.join(missing)}"
        
        # Проверка типов и значений числовых полей
        for field in self.REQUIRED_FIELDS:
            if field == 'customer_id':
                continue
            col = self.data[field]
            # Проверка числового типа
            if not np.issubdtype(col.dtype, np.number):
                try:
                    pd.to_numeric(col, errors='raise')
                except (ValueError, TypeError):
                    return False, f"Поле '{field}' должно содержать числовые значения"
            # Проверка на избыток пропусков
            null_share = col.isna().sum() / len(col)
            if null_share > 0.5:
                return False, f"Слишком много пропусков в поле '{field}' ({null_share:.0%})"
        
        # Проверка диапазонов для ключевых полей
        for field, (min_val, max_val) in NUMERIC_FIELDS.items():
            if field not in self.data.columns:
                continue
            col = pd.to_numeric(self.data[field], errors='coerce')
            valid = col.dropna()
            if len(valid) == 0:
                continue
            if (valid < min_val).any() or (valid > max_val).any():
                bad_count = ((valid < min_val) | (valid > max_val)).sum()
                return False, f"Поле '{field}': {bad_count} значений вне диапазона [{min_val}, {max_val}]"
        
        return True, None

    def get_customer_data(self, customer_id=None):
        """Получение данных клиента(ов)"""
        if self.data is None:
            return None
        
        if customer_id:
            return self.data[self.data['customer_id'] == customer_id].to_dict('records')
        return self.data.to_dict('records')
    
    def calculate_all_prices(self, pricing_model):
        """Расчет цен для всех клиентов"""
        if self.data is None:
            return None
        
        results = []
        for _, row in self.data.iterrows():
            customer_dict = row.to_dict()
            coefficient, final_price = pricing_model.calculate_price(customer_dict)
            
            results.append({
                'customer_id': customer_dict.get('customer_id'),
                'customer_name': customer_dict.get('customer_name'),
                'base_price': pricing_model.base_price,
                'coefficient': round(coefficient, 4),
                'final_price': round(final_price, 2)
            })
        
        logger.info("Рассчитаны цены для %d клиентов", len(results))
        return pd.DataFrame(results)
    
    def save_results(self, results_df, filepath):
        """Сохранение результатов расчета"""
        try:
            results_df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.info("Результаты сохранены в %s (%d записей)", filepath, len(results_df))
            return True, "Результаты сохранены"
        except Exception as e:
            logger.exception("Ошибка сохранения результатов в %s", filepath)
            return False, f"Ошибка сохранения: {str(e)}"