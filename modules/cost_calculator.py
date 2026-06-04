"""
Модуль расчёта стоимости информационных ресурсов (Лабораторная работа №1)
"""

from collections import defaultdict
from functools import reduce
from typing import Dict, List, Any


class CostCalculator:
    """Калькулятор стоимости информационных ресурсов"""

    def __init__(self, indices_by_year: Dict[int, float], resources: List[Dict]):
        """
        Инициализация калькулятора

        Args:
            indices_by_year: Индексы изменения цен по годам
            resources: Список информационных ресурсов
        """
        self.indices_by_year = indices_by_year
        self.resources = resources
        self.results = []
        self.ER = {}
        self.DeltaE = 0

    def get_index_for_year(self, year: int) -> float:
        """Возвращает индекс изменения цен для заданного года"""
        if year in self.indices_by_year:
            return self.indices_by_year[year]

        keys = sorted(self.indices_by_year.keys())
        prev = None
        for kyear in keys:
            if kyear <= year:
                prev = kyear
            else:
                break
        if prev is not None:
            return self.indices_by_year[prev]
        return self.indices_by_year[keys[-1]]

    def compute_S_priob(self, S_initial: float, year_acq: int, t_k: int, T_plan: int) -> float:
        """Вычисляет приведённую стоимость приобретения ресурса"""
        if S_initial is None:
            return 0.0
        if t_k < year_acq:
            return S_initial

        mult = 1.0
        for y in range(year_acq, t_k):
            mult *= self.get_index_for_year(y)

        factor = 1.0 - (t_k - year_acq) / max(1, T_plan)
        factor = max(factor, 0.0)
        return S_initial * mult * factor

    def compute_S_baz_for_dev_year(self, salaries: List, contribs: List, materials: float) -> float:
        """Считает базовую стоимость разработки за один год"""
        return sum(salaries) + sum(contribs) + materials

    def compute_S_nakopl(self, development: Dict, t_year: int) -> float:
        """Вычисляет накопленную стоимость разработки к определённому году"""
        first_dev = development["first_dev_year"]
        years = development["years_count"]
        S_nakopl = 0.0

        for i in range(years):
            year = first_dev + i
            salaries = development["salaries"][i] if i < len(development["salaries"]) else []
            contribs = development["contribs"][i] if i < len(development["contribs"]) else []
            materials = development["materials"][i] if i < len(development["materials"]) else 0.0
            S_baz_g = self.compute_S_baz_for_dev_year(salaries, contribs, materials)

            if i == 0:
                S_nakopl = S_baz_g
            else:
                idx = self.get_index_for_year(year - 1)
                S_nakopl = S_nakopl * idx + S_baz_g

        return S_nakopl

    def compute_S_razr(self, development: Dict, first_expl_year: int, current_expl_year: int, T_plan: int) -> float:
        """Приводит накопленную стоимость разработки к текущему году эксплуатации"""
        if development is None:
            return 0.0

        S_nakopl = self.compute_S_nakopl(development, current_expl_year)
        end_dev_year = development["first_dev_year"] + development["years_count"] - 1

        mult = 1.0
        for y in range(end_dev_year, current_expl_year):
            mult *= self.get_index_for_year(y)

        factor = 1.0 - (current_expl_year - first_expl_year) / max(1, T_plan)
        factor = max(factor, 0.0)

        return S_nakopl * mult * factor

    def compute_S_obsl(self, maintenance: Dict) -> float:
        """Вычисляет стоимость обслуживания ресурса"""
        if maintenance is None:
            return 0.0
        return sum(maintenance.get("salaries", [])) + sum(maintenance.get("contribs", [])) + maintenance.get(
            "materials", 0.0)

    def calculate_all_resources(self) -> List[Dict]:
        """Рассчитывает стоимости всех ресурсов"""
        self.results = []

        for res in self.resources:
            S_priob = 0.0
            if res.get("acquisition"):
                S_priob = self.compute_S_priob(
                    res["acquisition"].get("S_initial"),
                    res["acquisition"].get("year", 0),
                    res.get("current_exploitation_year", 0),
                    res.get("T_plan", 1)
                )

            S_razr = 0.0
            if res.get("development"):
                S_razr = self.compute_S_razr(
                    res.get("development"),
                    res.get("first_exploitation_year", 0),
                    res.get("current_exploitation_year", 0),
                    res.get("T_plan", 1)
                )

            S_obsl = 0.0
            if res.get("maintenance"):
                S_obsl = self.compute_S_obsl(res.get("maintenance"))

            Pk = res.get("profit_per_year", 0.0) or 0.0
            S_total = S_priob + S_razr + S_obsl + Pk

            self.results.append({
                "id": res["id"],
                "name": res["name"],
                "category": res["category"],
                "rank": res.get("rank"),
                "S_priob": int(round(S_priob)),
                "S_razr": int(round(S_razr)),
                "S_obsl": int(round(S_obsl)),
                "P_k": int(round(Pk)),
                "S_total": int(round(S_total))
            })

        return self.results

    def calculate_ER(self) -> Dict[int, float]:
        """Вычисляет средние стоимости по рангам"""
        rank_groups = defaultdict(list)

        for r in self.results:
            if r["category"] == 1 and r.get("rank") is not None:
                rank_groups[r["rank"]].append(r["S_total"])

        # Коррекция: ресурс с рангом 4 переносится в ранг 6
        if 4 in rank_groups and 6 in rank_groups:
            rank_groups[6].extend(rank_groups[4])
            del rank_groups[4]

        for rank, vals in rank_groups.items():
            self.ER[rank] = sum(vals) / len(vals) if vals else 0.0

        return self.ER

    def calculate_DeltaE(self) -> float:
        """Вычисляет средний рост одной ступени"""
        if not self.ER:
            self.calculate_ER()

        ranks = sorted(self.ER.keys())
        dE = []

        for i in range(len(ranks)):
            for j in range(i + 1, len(ranks)):
                r1, r2 = ranks[i], ranks[j]
                val = (self.ER[r2] / self.ER[r1]) ** (1 / (r2 - r1))
                dE.append(val)

        if dE:
            self.DeltaE = reduce(lambda x, y: x * y, dE) ** (1 / len(dE))
        else:
            self.DeltaE = 1.0

        return self.DeltaE

    def estimate_category2(self, resources_2cat: Dict[str, int]) -> Dict[str, float]:
        """Оценивает ресурсы 2-й категории"""
        if not self.ER or self.DeltaE == 0:
            self.calculate_ER()
            self.calculate_DeltaE()

        results = {}
        max_rank = max(self.ER.keys()) if self.ER else 0
        min_rank = min(self.ER.keys()) if self.ER else 0

        for name, rank in resources_2cat.items():
            if rank > max_rank:
                value = self.ER[max_rank] * self.DeltaE ** (rank - max_rank)
            else:
                value = self.ER[min_rank] / self.DeltaE ** (min_rank - rank)

            results[name] = value

        return results

    def get_full_report(self) -> Dict[str, Any]:
        """Возвращает полный отчёт по расчёту стоимости"""
        resources_cost = self.calculate_all_resources()
        er_values = self.calculate_ER()
        delta_e = self.calculate_DeltaE()

        # Ресурсы 2-й категории для примера
        resources_2cat_example = {
            "персональные данные сотрудников": 9,
            "разработки отдела планирования": 5,
            "резервные копии документов": 2
        }
        cat2_estimates = self.estimate_category2(resources_2cat_example)

        return {
            "resources_cost": resources_cost,
            "ER_values": er_values,
            "DeltaE": delta_e,
            "category2_estimates": cat2_estimates
        }