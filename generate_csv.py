# generate_csv.py
import sys
import os
import argparse
from datetime import datetime

# Добавляем путь к модулям проекта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.data_generator import CustomerDataGenerator

def main():
    """Универсальный генератор CSV файлов с данными клиентов"""
    
    parser = argparse.ArgumentParser(
        description='Генерация CSV файлов с данными клиентов для системы персонального ценообразования'
    )
    
    parser.add_argument('-n', '--number', type=int, default=10,
                       help='Количество клиентов (по умолчанию: 10)')
    parser.add_argument('-f', '--file', type=str, default=None,
                       help='Имя выходного файла (по умолчанию: customers_<N>_<timestamp>.csv)')
    parser.add_argument('-s', '--seed', type=int, default=None,
                       help='Seed для воспроизводимости (если не указан — каждый запуск даёт новые данные)')
    parser.add_argument('--no-dates', action='store_true',
                       help='Не включать даты в данные')
    parser.add_argument('--no-reference', action='store_true',
                       help='Не добавлять столбец reference_price_coefficient')
    parser.add_argument('--example', action='store_true',
                       help='Создать пример файла (10 клиентов)')
    
    args = parser.parse_args()
    
    # Создаем генератор
    generator = CustomerDataGenerator(seed=args.seed)
    
    if args.example:
        # Создаем пример
        print("Создание примера файла...")
        df = generator.generate_example_file(
            n_customers=10,
            filename=args.file or "example_customers.csv"
        )
        output_file = args.file or "example_customers.csv"
    else:
        # Генерируем основные данные
        print(f"Генерация данных {args.number} клиентов...")
        
        if args.file:
            output_file = args.file
        else:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"customers_{args.number}_{timestamp}.csv"
        
        df, output_file = generator.generate_and_save(
            n_customers=args.number,
            filename=output_file,
            include_dates=not args.no_dates,
            include_reference_coefficient=not args.no_reference,
        )
    
    # Дополнительная статистика
    print(f"Дополнительная статистика:")
    print(f"   • Частота покупок (среднее): {df['purchase_frequency'].mean():.1f} раз/мес")
    print(f"   • Доля возвратов: {df['return_rate'].mean()*100:.1f}%")
    print(f"   • ДР на неделе: {df['birthday_this_week'].sum()} клиентов")
    print(f"   • Карта лояльности: {df['loyalty_card'].sum()} клиентов")
    
    print(f"\nИспользование в приложении:")
    print(f"   1. Запустите приложение: python main.py")
    print(f"   2. Перейдите на вкладку 'Загрузка данных'")
    print(f"   3. Выберите файл: {output_file}")
    
    return df

if __name__ == "__main__":
    main()