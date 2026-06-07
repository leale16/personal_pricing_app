# Конфигурация весов
INITIAL_WEIGHTS = {
    'purchase_frequency': {
        'weight': -0.05,  # отрицательный = скидка частым покупателям
        'description': 'Частота покупок (целое число раз в месяц)',
        'range': (0, 10),
        'direction': 'negative'  # чем больше значение, тем меньше коэффициент
    },
    'avg_purchase_value': {
        'weight': -0.03,  # скидка за высокий средний чек
        'description': 'Средний чек (руб., с копейками)',
        'range': (500, 50000),
        'direction': 'negative'
    },
    'age': {
        'weight': 0.02,  # молодым скидка, пожилым надбавка
        'description': 'Возраст клиента',
        'range': (18, 70),
        'direction': 'positive'
    },
    'return_rate': {
        'weight': 0.10,  # штраф за возвраты
        'description': 'Доля возвращенных товаров',
        'range': (0, 0.3),
        'direction': 'positive'
    },
    'days_since_last_purchase': {
        'weight': 0.01,  # штраф за неактивность
        'description': 'Дней с последней покупки',
        'range': (1, 365),
        'direction': 'positive'
    },
    'birthday_this_week': {
        'weight': -0.15,  # большая скидка на день рождения
        'description': 'День рождения на этой неделе',
        'range': (0, 1),
        'direction': 'negative'
    },
    'loyalty_card': {
        'weight': -0.08,  # скидка держателям карт лояльности
        'description': 'Наличие карты лояльности',
        'range': (0, 1),
        'direction': 'negative'
    }
}

BASE_PRICE = 100000  # Базовая цена iPhone для примера
MIN_COEFFICIENT = -0.2  # Максимальная скидка 20%
MAX_COEFFICIENT = 0.2   # Максимальная надбавка 20%