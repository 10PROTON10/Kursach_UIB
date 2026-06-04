"""
Модуль для управления данными (импорт/экспорт/сброс)
"""

import json
import pickle
import csv
from datetime import datetime
from typing import Dict, Any, List
import os


class DataManager:
    """Менеджер для работы с данными приложения"""

    def __init__(self, resources: List[Dict], initial_resources: List[Dict]):
        """
        Инициализация менеджера данных

        Args:
            resources: Текущий список ресурсов
            initial_resources: Исходный список ресурсов (для сброса)
        """
        self.resources = resources
        self.initial_resources = initial_resources.copy()

        # Дополнительные данные для экспорта/импорта
        self.extra_data = {
            "indices_by_year": None,
            "pairwise_types": None,
            "vulnerabilities": None,
            "threats": None,
            "char_meta": None,
            "variant_data": None,
            "mechanisms": None,
            "base_level": None,
            "delta": None
        }

    def set_extra_data(self, **kwargs):
        """Устанавливает дополнительные данные"""
        for key, value in kwargs.items():
            if key in self.extra_data:
                self.extra_data[key] = value

    def get_current_state(self) -> Dict[str, Any]:
        """Возвращает текущее состояние всех данных"""
        return {
            "resources": self.resources,
            "timestamp": datetime.now().isoformat(),
            "resources_count": len(self.resources)
        }

    def export_to_json(self, filepath: str) -> bool:
        """Экспортирует данные в JSON файл"""
        try:
            data = {
                "version": "1.0",
                "export_date": datetime.now().isoformat(),
                "resources": self.resources,
                "resources_count": len(self.resources)
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка экспорта в JSON: {e}")
            return False

    def import_from_json(self, filepath: str) -> tuple:
        """Импортирует данные из JSON файла

        Returns:
            (success, message, imported_resources)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if "resources" not in data:
                return False, "Файл не содержит данных о ресурсах", None

            imported_resources = data["resources"]

            # Валидация структуры
            required_fields = ["id", "name", "category", "rank", "first_exploitation_year",
                               "current_exploitation_year", "T_plan", "profit_per_year"]

            for resource in imported_resources:
                for field in required_fields:
                    if field not in resource:
                        return False, f"Ресурс '{resource.get('name', 'unknown')}' не содержит поле '{field}'", None

            return True, f"Успешно импортировано {len(imported_resources)} ресурсов", imported_resources

        except json.JSONDecodeError as e:
            return False, f"Ошибка парсинга JSON: {e}", None
        except Exception as e:
            return False, f"Ошибка импорта: {e}", None

    def export_to_pickle(self, filepath: str) -> bool:
        """Экспортирует данные в Pickle файл (полное состояние)"""
        try:
            full_state = {
                "version": "1.0",
                "export_date": datetime.now().isoformat(),
                "resources": self.resources,
                "extra_data": self.extra_data
            }

            with open(filepath, 'wb') as f:
                pickle.dump(full_state, f)
            return True
        except Exception as e:
            print(f"Ошибка экспорта в Pickle: {e}")
            return False

    def import_from_pickle(self, filepath: str) -> tuple:
        """Импортирует данные из Pickle файла"""
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)

            if "resources" not in data:
                return False, "Файл не содержит данных о ресурсах", None

            return True, f"Успешно импортировано {len(data['resources'])} ресурсов", data["resources"]

        except Exception as e:
            return False, f"Ошибка импорта: {e}", None

    def export_to_csv(self, filepath: str) -> bool:
        """Экспортирует ресурсы в CSV файл"""
        try:
            with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)

                # Заголовки
                writer.writerow([
                    "ID", "Название", "Категория", "Ранг", "Первый год экспл.",
                    "Текущий год экспл.", "Плановый срок", "Прибыль в год",
                    "Приобретён", "Разработан", "Обслуживается"
                ])

                # Данные
                for res in self.resources:
                    writer.writerow([
                        res["id"],
                        res["name"],
                        res["category"],
                        res["rank"],
                        res["first_exploitation_year"],
                        res["current_exploitation_year"],
                        res["T_plan"],
                        res["profit_per_year"],
                        "Да" if res.get("acquisition") else "Нет",
                        "Да" if res.get("development") else "Нет",
                        "Да" if res.get("maintenance") else "Нет"
                    ])

            return True
        except Exception as e:
            print(f"Ошибка экспорта в CSV: {e}")
            return False

    def reset_to_initial(self) -> List[Dict]:
        """Сбрасывает ресурсы до начальных значений"""
        # Создаём глубокую копию начальных ресурсов
        import copy
        self.resources = copy.deepcopy(self.initial_resources)
        return self.resources

    def clear_all_resources(self) -> List[Dict]:
        """Очищает все ресурсы"""
        self.resources = []
        return self.resources

    def add_resources(self, new_resources: List[Dict]) -> List[Dict]:
        """Добавляет ресурсы с проверкой конфликта ID"""
        # Находим максимальный ID
        max_id = max([r["id"] for r in self.resources]) if self.resources else 0

        for resource in new_resources:
            if resource.get("id") is None:
                max_id += 1
                resource["id"] = max_id
            else:
                # Проверяем, не занят ли ID
                existing = [r for r in self.resources if r["id"] == resource["id"]]
                if existing:
                    # Переназначаем ID
                    max_id += 1
                    resource["id"] = max_id

            self.resources.append(resource)

        return self.resources

    def get_statistics(self) -> Dict[str, Any]:
        """Возвращает статистику по текущим данным"""
        total_profit = sum([r.get("profit_per_year", 0) for r in self.resources])

        # Вычисляем общую стоимость всех ресурсов (используя рассчитанные итоговые стоимости)
        total_value = 0
        for r in self.resources:
            # Стоимость приобретения с учётом индексов
            acquisition = 0
            if r.get("acquisition"):
                S_initial = r["acquisition"].get("S_initial", 0)
                year_acq = r["acquisition"].get("year", 0)
                t_k = r.get("current_exploitation_year", 0)
                T_plan = r.get("T_plan", 1)

                if t_k >= year_acq and year_acq > 0:
                    # Упрощённый расчёт с индексами (для статистики)
                    years_diff = t_k - year_acq
                    factor = 1.0 - years_diff / max(1, T_plan)
                    factor = max(factor, 0.0)
                    acquisition = S_initial * (1.08 ** years_diff) * factor  # примерный индекс
                else:
                    acquisition = S_initial

            # Стоимость разработки
            development = 0
            if r.get("development"):
                # Упрощённая оценка стоимости разработки
                dev_data = r["development"]
                salaries_sum = sum([sum(year_salaries) for year_salaries in dev_data.get("salaries", [])])
                contribs_sum = sum([sum(year_contribs) for year_contribs in dev_data.get("contribs", [])])
                materials_sum = sum(dev_data.get("materials", []))
                development = salaries_sum + contribs_sum + materials_sum

            # Стоимость обслуживания
            maintenance = 0
            if r.get("maintenance"):
                maint_data = r["maintenance"]
                maintenance = sum(maint_data.get("salaries", [])) + sum(
                    maint_data.get("contribs", [])) + maint_data.get("materials", 0)

            # Итоговая стоимость ресурса
            resource_value = acquisition + development + maintenance + r.get("profit_per_year", 0)
            total_value += resource_value

        total_resources = len(self.resources)

        stats = {
            "total_resources": total_resources,
            "category_1_count": len([r for r in self.resources if r.get("category") == 1]),
            "category_2_count": len([r for r in self.resources if r.get("category") == 2]),
            "acquired_count": len([r for r in self.resources if r.get("acquisition")]),
            "developed_count": len([r for r in self.resources if r.get("development")]),
            "maintained_count": len([r for r in self.resources if r.get("maintenance")]),
            "profitable_count": len([r for r in self.resources if r.get("profit_per_year", 0) > 0]),
            "total_profit": total_profit,
            "total_value": total_value,
            "avg_rank": sum([r.get("rank", 0) for r in self.resources]) / total_resources if total_resources > 0 else 0,
            "min_rank": min([r.get("rank", 10) for r in self.resources]) if self.resources else 0,
            "max_rank": max([r.get("rank", 0) for r in self.resources]) if self.resources else 0,
        }
        return stats