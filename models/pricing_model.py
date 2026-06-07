# Логика расчета цен
# pricing_model.py (адаптация из прототипа)
import numpy as np
import pandas as pd
from config_weights import INITIAL_WEIGHTS, BASE_PRICE, MIN_COEFFICIENT, MAX_COEFFICIENT

class PricingModel:
    def __init__(self, weights=None, base_price=None, min_coefficient=None, max_coefficient=None):
        self.weights = weights or INITIAL_WEIGHTS
        self.base_price = base_price if base_price is not None else BASE_PRICE
        self.min_coefficient = min_coefficient if min_coefficient is not None else MIN_COEFFICIENT
        self.max_coefficient = max_coefficient if max_coefficient is not None else MAX_COEFFICIENT
        
    def calculate_coefficient(self, customer_data):
        """Расчет персонального коэффициента для клиента"""
        coefficient = 0.0
        
        for factor, params in self.weights.items():
            if factor not in customer_data:
                continue
            value = customer_data[factor]
            # Пропускаем отсутствующие или невалидные значения (None, NaN)
            if pd.isna(value) or value is None:
                continue
            weight = params['weight']
            
            # Нормализация значения
            min_val, max_val = params['range']
            if max_val > min_val:  # избегаем деления на ноль
                normalized = (value - min_val) / (max_val - min_val)
            else:
                normalized = 0
            
            # Применение веса с учетом направления
            if params['direction'] == 'negative':
                coefficient += weight * (1 - normalized)
            else:
                coefficient += weight * normalized
        
        # Ограничение коэффициента (используем значения из модели)
        coefficient = np.clip(coefficient, self.min_coefficient, self.max_coefficient)
        return coefficient
    
    def calculate_price(self, customer_data):
        """Расчет итоговой цены для клиента"""
        coefficient = self.calculate_coefficient(customer_data)
        final_price = self.base_price * (1 + coefficient)
        return coefficient, final_price
    
    def update_weights(self, new_weights):
        """Обновление весов факторов"""
        self.weights = new_weights
    
    def get_weights(self):
        """Получение текущих весов"""
        return self.weights