# Валидаторы
# validators.py
class InputValidators:
    @staticmethod
    def validate_weight(value):
        """Валидация веса коэффициента (-0.1 до +0.1 как в задании)"""
        try:
            val = float(value)
            if -0.1 <= val <= 0.1:
                return True, val
            else:
                return False, "Вес должен быть в диапазоне [-0.1, 0.1]"
        except ValueError:
            return False, "Введите числовое значение"
    
    @staticmethod
    def validate_price(value):
        """Валидация цены"""
        try:
            val = float(value)
            if val > 0:
                return True, val
            else:
                return False, "Цена должна быть положительной"
        except ValueError:
            return False, "Введите числовое значение"