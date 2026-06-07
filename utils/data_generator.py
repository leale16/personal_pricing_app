# utils/data_generator.py
import secrets
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

from config_weights import MAX_COEFFICIENT, MIN_COEFFICIENT
from models.pricing_model import PricingModel

class CustomerDataGenerator:
    """
    seed=None — каждый новый экземпляр даёт новый набор «случайных» данных
    (удобно для курсовой и демо). seed=int — воспроизводимый результат (тесты, CLI -s).
    """
    def __init__(self, seed=None):
        if seed is None:
            seed = secrets.randbits(32)
        self.seed = seed
        self._rng = np.random.default_rng(seed)

    def generate_customers(
        self,
        n_customers=100,
        include_dates=True,
        include_reference_coefficient=True,
    ):
        """Генерация синтетических данных клиентов"""
        now = datetime.now()
        rng = self._rng

        # Дни с последней покупки — единый источник правды для last_purchase_date
        days_since_last = rng.integers(1, 366, size=n_customers)

        data = {
            'customer_id': [f'CUST_{i:03d}' for i in range(1, n_customers + 1)],
            'customer_name': [f'Клиент_{i}' for i in range(1, n_customers + 1)],

            'age': rng.integers(18, 70, size=n_customers),
            'gender': rng.choice(['М', 'Ж'], size=n_customers),
            'city': rng.choice(
                ['Москва', 'СПб', 'Новосибирск', 'Екатеринбург', 'Казань'],
                size=n_customers,
            ),

            # Частота покупок — целое число раз в месяц (0…10, как в конфиге модели)
            'purchase_frequency': rng.integers(0, 11, size=n_customers),
            # Средний чек — рубли с копейками
            'avg_purchase_value': np.round(rng.uniform(500.0, 50000.0, size=n_customers), 2),
            # total_purchases задаётся ниже при include_dates (согласованность с lifetime)
            'days_since_last_purchase': days_since_last,

            'return_rate': np.round(rng.uniform(0.0, 0.3, size=n_customers), 3),

            'birthday_this_week': rng.choice([0, 1], size=n_customers, p=[0.9, 0.1]),
            'loyalty_card': rng.choice([0, 1], size=n_customers, p=[0.3, 0.7]),

            'interest_electronics': rng.choice([0, 1], size=n_customers, p=[0.5, 0.5]),
            'interest_clothing': rng.choice([0, 1], size=n_customers, p=[0.6, 0.4]),
            'interest_home': rng.choice([0, 1], size=n_customers, p=[0.7, 0.3]),
        }

        if include_dates:
            # Регистрация не позже последней покупки: reg_days_ago >= days_since_last
            extra_before_last = rng.integers(0, 365 * 2 + 1, size=n_customers)
            reg_days_ago = days_since_last + extra_before_last
            data['registration_date'] = [
                now - timedelta(days=int(d)) for d in reg_days_ago
            ]
            # last_purchase_date согласован с days_since_last_purchase
            data['last_purchase_date'] = [
                now - timedelta(days=int(d)) for d in days_since_last
            ]

        df = pd.DataFrame(data)

        if include_dates:
            df['customer_lifetime_days'] = (
                now - pd.to_datetime(df['registration_date'])
            ).dt.days
            # Пересчёт дней по календарю (устраняет расхождение из-за округления дат)
            df['days_since_last_purchase'] = (
                now - pd.to_datetime(df['last_purchase_date'])
            ).dt.days.clip(lower=1, upper=365)
            # Согласованность: число покупок не превышает реалистичный потолок от «возраста» клиента
            lifetime = df['customer_lifetime_days'].clip(lower=1).astype(np.int64)
            max_tp = np.minimum(200, np.maximum(1, lifetime.to_numpy()))
            df['total_purchases'] = rng.integers(1, max_tp + 1).astype(int)
        else:
            df['total_purchases'] = rng.integers(1, 200, size=n_customers)

        if include_reference_coefficient:
            pm = PricingModel()
            coeffs = df.apply(
                lambda r: pm.calculate_coefficient(r.to_dict()),
                axis=1,
            ).to_numpy(dtype=float)
            noise = rng.normal(0.0, 0.02, size=n_customers)
            ref = np.clip(coeffs + noise, MIN_COEFFICIENT, MAX_COEFFICIENT)
            df['reference_price_coefficient'] = np.round(ref, 4)

        return df

    def generate_and_save(
        self,
        n_customers=100,
        filename=None,
        include_dates=True,
        include_reference_coefficient=True,
    ):
        """Генерация и сохранение данных в CSV"""
        if filename is None:
            filename = f"customers_{n_customers}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        df = self.generate_customers(
            n_customers,
            include_dates,
            include_reference_coefficient=include_reference_coefficient,
        )
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        
        print(f"Создан файл: {filename}")
        print(f"Статистика:")
        print(f"   • Клиентов: {len(df)}")
        print(f"   • Средний возраст: {df['age'].mean():.1f} лет")
        print(f"   • Средний чек: {df['avg_purchase_value'].mean():,.2f} руб".replace(",", " "))
        
        return df, filename
    
    def generate_example_file(self, n_customers=10, filename="example_customers.csv"):
        """Создание примера файла для демонстрации"""
        df = self.generate_customers(n_customers, include_dates=False)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        return df
    
    @staticmethod
    def get_available_datasets():
        """Получение списка доступных CSV файлов в текущей директории"""
        datasets = []
        for file in os.listdir('.'):
            if file.endswith('.csv') and file.startswith('customers_'):
                datasets.append(file)
        return datasets