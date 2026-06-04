#!/usr/bin/env python3
"""
Инструментальный комплекс для оценки параметров информационной безопасности
Объединение трёх лабораторных работ:
1. Оценка стоимости информационных ресурсов
2. Оценка частот возникновения угроз
3. Расчёт вероятностей реализации угроз
"""

import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow


def main():
    """Главная функция"""
    try:
        app = MainWindow()
        app.run()
    except KeyboardInterrupt:
        print("\nПриложение закрыто пользователем")
    except Exception as e:
        print(f"Критическая ошибка: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()