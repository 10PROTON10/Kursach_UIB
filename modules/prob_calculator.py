"""
Модуль расчёта вероятностей реализации угроз безопасности (Лабораторная работа №3)
"""

from typing import Dict, List, Tuple, Any


class ProbabilityCalculator:
    """Калькулятор вероятностей реализации угроз"""

    def __init__(self, char_meta: Dict, variant_data: Dict, mechanisms: Dict,
                 base_level: Dict, delta: Dict):
        """
        Инициализация калькулятора

        Args:
            char_meta: Метаданные характеристик
            variant_data: Данные варианта
            mechanisms: Словарь механизмов защиты
            base_level: Базовые уровни для качественных характеристик
            delta: Пределы достаточности для угроз
        """
        self.char_meta = char_meta
        self.variant_data = variant_data
        self.mechanisms = mechanisms
        self.base_level = base_level
        self.delta = delta

        self.membership_values = {}
        self.x_by_mech = {}
        self.probabilities = {}

    # Функции принадлежности
    def _mu_low(self, y: float) -> float:
        if y <= 2.0:
            return 1.0
        if y >= 4.0:
            return 0.0
        return (4.0 - y) / 2.0

    def _mu_below_avg(self, y: float) -> float:
        if y <= 2.0:
            return 1.0
        if y >= 5.0:
            return 0.0
        return (5.0 - y) / 3.0

    def _mu_avg(self, y: float) -> float:
        if y <= 2.0 or y >= 8.0:
            return 0.0
        if y <= 5.0:
            return (y - 2.0) / 3.0
        return (8.0 - y) / 3.0

    def _mu_above_avg(self, y: float) -> float:
        if y <= 5.0:
            return 0.0
        if y >= 8.0:
            return 1.0
        return (y - 5.0) / 3.0

    def _mu_high(self, y: float) -> float:
        if y <= 6.0:
            return 0.0
        if y >= 8.0:
            return 1.0
        return (y - 6.0) / 2.0

    def _mu_very_high(self, y: float) -> float:
        return self._mu_high(y) ** 2

    def _mu_not_below_avg(self, y: float) -> float:
        return 1.0 - self._mu_below_avg(y)

    def get_membership_function(self, level: str):
        """Возвращает функцию принадлежности по названию уровня"""
        functions = {
            "низкий": self._mu_low,
            "ниже среднего": self._mu_below_avg,
            "средний": self._mu_avg,
            "выше среднего": self._mu_above_avg,
            "высокий": self._mu_high,
            "очень высокий": self._mu_very_high,
            "не ниже среднего": self._mu_not_below_avg,
        }
        return functions.get(level, self._mu_avg)

    def membership_y(self, char_id: str, raw_value: float) -> float:
        """Вычисляет степень принадлежности для характеристики"""
        kind, _, _ = self.char_meta[char_id]

        if kind == "qual":
            func = self.get_membership_function(self.base_level[char_id])
            y = func(float(raw_value))
        else:
            y = float(raw_value)

        return max(0.0, min(1.0, y))

    def calculate_membership_values(self) -> Dict[str, float]:
        """Вычисляет степени принадлежности для всех характеристик"""
        self.membership_values = {}

        for char_id, raw in sorted(self.variant_data.items()):
            self.membership_values[char_id] = self.membership_y(char_id, raw)

        return self.membership_values

    def mechanism_quality(self, mech_no: int) -> Tuple[float, List[Tuple[str, float, float]]]:
        """Вычисляет качество механизма защиты"""
        if not self.membership_values:
            self.calculate_membership_values()

        details = []
        x_q = 0.0
        prefix = f"{mech_no}."

        for char_id, raw in self.variant_data.items():
            if not char_id.startswith(prefix):
                continue

            _, sigma, _ = self.char_meta[char_id]
            y = self.membership_values[char_id]
            contrib = y * sigma
            x_q += contrib
            details.append((char_id, y, contrib))

        details.sort(key=lambda d: d[0])
        return x_q, details

    def calculate_all_mechanisms_quality(self) -> Dict[int, float]:
        """Вычисляет качество всех механизмов защиты"""
        self.x_by_mech = {}

        for mech_no in sorted(self.mechanisms.keys()):
            x_q, _ = self.mechanism_quality(mech_no)
            self.x_by_mech[mech_no] = x_q

        return self.x_by_mech

    def threat_probability(self, threat_id: str) -> Tuple[float, List[Tuple[int, float]]]:
        """Вычисляет вероятность реализации угрозы"""
        if not self.x_by_mech:
            self.calculate_all_mechanisms_quality()

        deltas = self.delta.get(threat_id, {})
        if not deltas:
            return 1.0, []

        p = 1.0
        details = []

        for mech_no in sorted(deltas.keys()):
            delta_val = deltas[mech_no]
            x_q = self.x_by_mech.get(mech_no, 0.0)
            factor = 1.0 - delta_val * x_q
            p *= factor
            details.append((mech_no, factor))

        return p, details

    def calculate_all_threat_probabilities(self) -> Dict[str, float]:
        """Вычисляет вероятности для всех угроз"""
        self.probabilities = {}

        for threat_id in sorted(self.delta.keys()):
            p, _ = self.threat_probability(threat_id)
            self.probabilities[threat_id] = p

        return self.probabilities

    def get_threat_level(self, p: float) -> str:
        """Определяет уровень угрозы по вероятности"""
        if p < 0.3:
            return "НИЗКАЯ"
        elif p < 0.6:
            return "СРЕДНЯЯ"
        else:
            return "ВЫСОКАЯ"

    def get_top_threats(self, n: int = 10) -> List[Tuple[str, float]]:
        """Возвращает топ-N самых опасных угроз"""
        if not self.probabilities:
            self.calculate_all_threat_probabilities()

        sorted_threats = sorted(self.probabilities.items(), key=lambda x: x[1], reverse=True)
        return sorted_threats[:n]

    def analyze_weakest_mechanism(self, threat_id: str) -> Dict[str, Any]:
        """Анализирует самый слабый механизм для заданной угрозы"""
        if not self.x_by_mech:
            self.calculate_all_mechanisms_quality()

        deltas = self.delta.get(threat_id, {})
        if not deltas:
            return {"error": "Нет данных о механизмах для этой угрозы"}

        mech_list = []
        for mech_no in sorted(deltas.keys()):
            delta_val = deltas[mech_no]
            x_q = self.x_by_mech.get(mech_no, 0.0)
            mech_list.append((mech_no, x_q, delta_val))

        mech_list.sort(key=lambda x: (x[1], -x[2]))
        weakest = mech_list[0]

        # Находим худшую характеристику в этом механизме
        prefix = f"{weakest[0]}."
        worst_char = None
        worst_char_y = 1.0

        for char_id, y in self.membership_values.items():
            if char_id.startswith(prefix) and y < worst_char_y:
                worst_char_y = y
                worst_char = char_id

        return {
            "weakest_mechanism": weakest[0],
            "weakest_mech_quality": weakest[1],
            "weakest_mech_delta": weakest[2],
            "worst_characteristic": worst_char,
            "worst_char_y": worst_char_y
        }

    def get_full_report(self) -> Dict[str, Any]:
        """Возвращает полный отчёт по расчёту вероятностей"""
        probabilities = self.calculate_all_threat_probabilities()
        mechanisms_quality = self.calculate_all_mechanisms_quality()
        top_threats = self.get_top_threats(10)

        # Вычисление средней и общей вероятности
        avg_p = sum(probabilities.values()) / len(probabilities) if probabilities else 0
        total_p = 1.0
        for p in probabilities.values():
            total_p *= p

        # Определение самых слабых механизмов (x_q < 0.4)
        weak_mechanisms = []
        for mech_no, x_q in mechanisms_quality.items():
            if x_q < 0.4:
                weak_mechanisms.append((mech_no, self.mechanisms[mech_no], x_q))
        weak_mechanisms.sort(key=lambda x: x[2])

        return {
            "probabilities": probabilities,
            "mechanisms_quality": mechanisms_quality,
            "top_threats": top_threats,
            "avg_probability": avg_p,
            "total_probability": total_p,
            "weak_mechanisms": weak_mechanisms,
            "total_threats": len(probabilities)
        }