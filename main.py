# Точка входа
import sys
import os
import logging
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from views.main_window import MainWindow
from utils.styles import APP_STYLES

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('personal_pricing')

def main():
    """Точка входа в приложение"""
    logger.info("Запуск приложения персонального ценообразования")
    # Создаем директории, если их нет
    os.makedirs('data', exist_ok=True)
    os.makedirs('exports', exist_ok=True)
    
    # Создаем экземпляр приложения
    app = QApplication(sys.argv)
    
    # Настраиваем глобальные стили
    app.setStyle('Fusion')
    
    # Настраиваем шрифт по умолчанию
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Применяем кастомные стили
    app.setStyleSheet(APP_STYLES['main_window'])
    
    # Создаем главное окно
    window = MainWindow()
    window.show()
    
    # Запускаем цикл событий
    logger.info("Приложение готово к работе")
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()