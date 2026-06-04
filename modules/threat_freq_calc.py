"""
Модуль расчёта относительных частот возникновения угроз (Лабораторная работа №2)
"""

import numpy as np
from typing import Dict, List, Tuple, Any


class ThreatFrequencyCalculator:
    """Калькулятор относительных частот возникновения угроз"""

    def __init__(self, pairwise_types, vulnerabilities, threats):
        """
        Инициализация калькулятора

        Args:
            pairwise_types: Матрица парных сравнений типов
            vulnerabilities: Список уязвимостей
            threats: Словарь угроз и связанных с ними уязвимостей
        """
        self.pairwise_types = np.array(pairwise_types)
        self.vulnerabilities = vulnerabilities
        self.threats = threats

        self.all_vulnerabilities = []
        self.vuln_index = {}
        self.threat_list = []
        self.threat_index = {}
        self.omega_l = None
        self.p_l = None
        self.groups = []

    def pairwise_to_significance_matrix(self) -> np.ndarray:
        """Преобразование матрицы парных сравнений в матрицу значимостей"""
        n = self.pairwise_types.shape[0]
        significance = np.ones((n, n))

        for i in range(n):
            for j in range(n):
                if i != j:
                    value = self.pairwise_types[i, j]
                    if value >= 0:
                        significance[i, j] = value + 1
                    else:
                        significance[i, j] = 1.0 / (abs(value) + 1)

        return significance

    def build_vulnerability_list(self) -> List[str]:
        """Строит список всех уязвимостей"""
        self.all_vulnerabilities = []
        for vuln in self.vulnerabilities:
            type_num, group_num, num = vuln
            vuln_str = f"{type_num}.{group_num}.{num}"
            self.all_vulnerabilities.append(vuln_str)

        self.all_vulnerabilities.sort()
        self.vuln_index = {vuln: i for i, vuln in enumerate(self.all_vulnerabilities)}
        return self.all_vulnerabilities

    def build_threat_list(self) -> List[str]:
        """Строит список всех угроз"""
        self.threat_list = sorted(self.threats.keys())
        self.threat_index = {threat: i for i, threat in enumerate(self.threat_list)}
        return self.threat_list

    def build_M_gamma_vuln(self, M_gamma: np.ndarray) -> np.ndarray:
        """Строит матрицу значимостей уязвимостей"""
        if not self.all_vulnerabilities:
            self.build_vulnerability_list()

        s = len(self.all_vulnerabilities)
        vuln_types = []

        for vuln in self.all_vulnerabilities:
            type_num = int(vuln.split('.')[0]) - 1
            vuln_types.append(type_num)

        M_gamma_vuln = np.ones((s, s))

        for i in range(s):
            for j in range(s):
                if i != j:
                    type_i = vuln_types[i]
                    type_j = vuln_types[j]
                    M_gamma_vuln[i, j] = M_gamma[type_i, type_j]

        return M_gamma_vuln

    def build_M_PSS(self) -> np.ndarray:
        """Строит матрицу причинно-следственных связей"""
        if not self.all_vulnerabilities:
            self.build_vulnerability_list()
        if not self.threat_list:
            self.build_threat_list()

        n = len(self.threat_list)
        s = len(self.all_vulnerabilities)
        M_PSS = np.zeros((n, s))

        for threat_idx, threat in enumerate(self.threat_list):
            for vuln_str in self.threats[threat]:
                if vuln_str in self.vuln_index:
                    M_PSS[threat_idx, self.vuln_index[vuln_str]] = 1

        return M_PSS

    def calculate_omega_l(self) -> np.ndarray:
        """Вычисляет ω_l - интегральную критичность угроз"""
        # Шаг 1: Матрица значимостей типов
        M_gamma = self.pairwise_to_significance_matrix()

        # Шаг 2: Матрица значимостей уязвимостей
        M_gamma_vuln = self.build_M_gamma_vuln(M_gamma)

        # Шаг 3: Матрица причинно-следственных связей
        M_PSS = self.build_M_PSS()

        # Шаг 4: M_PK = M_PSS × M_gamma_vuln
        M_PK = np.dot(M_PSS, M_gamma_vuln)

        # Шаг 5: ω_l = сумма по строке M_PK
        self.omega_l = np.sum(M_PK, axis=1)

        return self.omega_l

    def calculate_p_l(self) -> np.ndarray:
        """Вычисляет относительные частоты возникновения угроз"""
        if self.omega_l is None:
            self.calculate_omega_l()

        self.p_l = self.omega_l / np.sum(self.omega_l)
        return self.p_l

    def cluster_threats(self, max_group_size: int = None) -> List[List[str]]:
        """
        Кластеризация угроз по алгоритму из методички

        Args:
            max_group_size: Максимальный размер группы

        Returns:
            Список групп угроз
        """
        if self.p_l is None:
            self.calculate_p_l()

        N = len(self.threat_list)

        if max_group_size is None:
            max_group_size = min(10, max(2, N // 3))

        # Построение матрицы расстояний
        distance_matrix = np.zeros((N, N))
        for i in range(N):
            for j in range(N):
                if i != j:
                    distance_matrix[i, j] = abs(self.p_l[i] - self.p_l[j])

        # Вычисление средних расстояний
        avg_distances = []
        for i in range(N):
            total_dist = 0
            count = 0
            for j in range(N):
                if i != j:
                    total_dist += distance_matrix[i, j]
                    count += 1
            avg_distances.append(total_dist / count if count > 0 else 0)

        # Прямой проход
        used_forward = set()
        groups_forward = []

        for i, base in enumerate(self.threat_list):
            if base in used_forward:
                continue

            candidates = []
            for other in self.threat_list:
                if other == base or other in used_forward:
                    continue
                if distance_matrix[i, self.threat_index[other]] < avg_distances[i]:
                    candidates.append((other, distance_matrix[i, self.threat_index[other]]))

            candidates.sort(key=lambda x: x[1])

            group = [base]
            for c, _ in candidates:
                if len(group) >= max_group_size:
                    break
                group.append(c)

            for t in group:
                used_forward.add(t)
            groups_forward.append(group)

        # Обратный проход
        used_backward = set()
        groups_backward = []

        for i in reversed(range(N)):
            base = self.threat_list[i]
            if base in used_backward:
                continue

            candidates = []
            for other in self.threat_list:
                if other == base or other in used_backward:
                    continue
                if distance_matrix[i, self.threat_index[other]] < avg_distances[i]:
                    candidates.append((other, distance_matrix[i, self.threat_index[other]]))

            candidates.sort(key=lambda x: x[1])

            group = [base]
            for c, _ in candidates:
                if len(group) >= max_group_size:
                    break
                group.append(c)

            for t in group:
                used_backward.add(t)
            groups_backward.append(group)

        # Однозначно распределяемые угрозы
        final_groups = []
        assigned = set()

        for gf in groups_forward:
            for gb in groups_backward:
                common = list(set(gf) & set(gb))
                if len(common) >= 2:
                    if not any(t in assigned for t in common):
                        final_groups.append(common)
                        assigned.update(common)

        # Неоднозначно распределяемые угрозы
        remaining = [t for t in self.threat_list if t not in assigned]

        for threat in remaining:
            best_group = None
            best_distance = float("inf")

            for group in final_groups:
                for t in group:
                    d = abs(self.p_l[self.threat_index[threat]] - self.p_l[self.threat_index[t]])
                    if d < best_distance:
                        best_distance = d
                        best_group = group

            if best_group:
                best_group.append(threat)
                assigned.add(threat)

        self.groups = final_groups
        return self.groups

    def get_threat_frequencies(self) -> Dict[str, float]:
        """Возвращает словарь частот угроз"""
        if self.p_l is None:
            self.calculate_p_l()

        return {self.threat_list[i]: self.p_l[i] for i in range(len(self.threat_list))}

    def get_full_report(self) -> Dict[str, Any]:
        """Возвращает полный отчёт по расчёту частот угроз"""
        frequencies = self.get_threat_frequencies()
        groups = self.cluster_threats()

        # Сортировка угроз по убыванию частоты
        sorted_threats = sorted(frequencies.items(), key=lambda x: x[1], reverse=True)

        return {
            "total_threats": len(self.threat_list),
            "total_vulnerabilities": len(self.all_vulnerabilities),
            "frequencies": frequencies,
            "sorted_threats": sorted_threats,
            "groups": groups
        }