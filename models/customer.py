# Класс клиента
# customer.py
class Customer:
    def __init__(self, customer_data):
        self.customer_id = customer_data.get('customer_id')
        self.name = customer_data.get('customer_name')
        self.age = customer_data.get('age')
        self.purchase_frequency = customer_data.get('purchase_frequency')
        self.avg_purchase_value = customer_data.get('avg_purchase_value')
        self.return_rate = customer_data.get('return_rate')
        self.birthday_this_week = customer_data.get('birthday_this_week', 0)
        self.loyalty_card = customer_data.get('loyalty_card', 0)
        self.days_since_last_purchase = customer_data.get('days_since_last_purchase')
        
    def get_profile_summary(self):
        """Краткое описание профиля клиента"""
        return {
            'ID': self.customer_id,
            'Имя': self.name,
            'Возраст': self.age if self.age is not None else '—',
            'Частота покупок': f"{int(self.purchase_frequency)}/мес" if self.purchase_frequency is not None else "—",
            'Средний чек': f"{self.avg_purchase_value:,.2f} руб".replace(",", " ") if self.avg_purchase_value is not None else "—",
            'Возвраты': f"{self.return_rate*100:.1f}%" if self.return_rate is not None else "—",
            'ДР на неделе': 'Да' if self.birthday_this_week else 'Нет',
            'Карта лояльности': 'Да' if self.loyalty_card else 'Нет'
        }