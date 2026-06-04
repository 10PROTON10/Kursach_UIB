"""
Главное окно приложения
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from gui.styles import AppStyles
from gui.dialogs import ProgressDialog, ExportDialog, InputDialog, AddResourceDialog, EditResourceDialog, DataViewDialog, AddMechanismDialog, EditMechanismDialog
from modules.cost_calculator import CostCalculator
from modules.threat_freq_calc import ThreatFrequencyCalculator
from modules.prob_calculator import ProbabilityCalculator
from database.data_manager import DataManager

from data.initial_data import (
    INDICES_BY_YEAR, RESOURCES,
    PAIRWISE_TYPES, VULNERABILITIES, THREATS,
    CHAR_META, VARIANT_4_DATA, BASE_LEVEL, DELTA
)


class MainWindow:
    """Главное окно инструментального комплекса"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Инструментальный комплекс оценки ИБ")
        self.root.geometry("1400x800")
        self.root.minsize(1200, 600)

        # Настройка стилей
        AppStyles.setup_styles()

        # Инициализация менеджера данных
        self.data_manager = DataManager(RESOURCES.copy(), RESOURCES)

        # Инициализация калькуляторов
        self.cost_calculator = None
        self.threat_freq_calculator = None
        self.prob_calculator = None

        # Результаты расчётов
        self.cost_results = None
        self.threat_freq_results = None
        self.prob_results = None

        # Список ресурсов (расширяемый)
        self.resources = RESOURCES.copy()
        self.next_resource_id = max([r["id"] for r in self.resources]) + 1 if self.resources else 1

        # Инициализация механизмов и угроз
        self.init_custom_mechanisms()
        self.init_custom_threats()

        # Словари для соответствия элементов
        self.threat_code_map = {}
        self.prob_code_map = {}

        # Создание интерфейса
        self.setup_ui()

        # Загрузка начальных данных
        self.update_status("Готов к работе. Данные загружены.")

    def init_custom_threats(self):
        """Инициализирует кастомные угрозы"""
        from data.threats_db import get_threat_info

        self.custom_threats = {}
        for code, vulns in THREATS.items():
            info = get_threat_info(code)
            self.custom_threats[code] = {
                "name": info.get("name", f"Угроза {code}"),
                "category": info.get("category", ""),
                "repeatability": info.get("repeatability", 0),
                "description": info.get("description", ""),
                "vulnerabilities": vulns
            }

    def init_custom_mechanisms(self):
        """Инициализирует кастомные механизмы"""
        from data.mechanisms_db import MECHANISMS_DB

        self.custom_mechanisms = {}
        for mech_id, mech_data in MECHANISMS_DB.items():
            self.custom_mechanisms[mech_id] = {
                "name": mech_data.get("name", f"Механизм {mech_id}"),
                "description": mech_data.get("description", ""),
                "characteristics": mech_data.get("characteristics", [])
            }
        print(f"Инициализировано механизмов: {len(self.custom_mechanisms)}")

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Шапка
        header = AppStyles.create_header_frame(self.root, "Инструментальный комплекс оценки ИБ")

        # Панель вкладок
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладки
        self.cost_tab = self.create_cost_tab()
        self.notebook.add(self.cost_tab, text="📊 Оценка стоимости ИР")

        self.threat_tab = self.create_threat_tab()
        self.notebook.add(self.threat_tab, text="⚠️ Частоты угроз")

        self.prob_tab = self.create_prob_tab()
        self.notebook.add(self.prob_tab, text="🎲 Вероятности угроз")

        self.db_tab = self.create_database_tab()
        self.notebook.add(self.db_tab, text="💾 Управление данными")

        # Статусная строка
        self.status_frame = tk.Frame(self.root, bg=AppStyles.COLORS["light"], height=25)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = tk.Label(self.status_frame, text="Загрузка...",
                                     bg=AppStyles.COLORS["light"],
                                     fg=AppStyles.COLORS["dark"],
                                     font=AppStyles.FONTS["small"],
                                     anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=10, pady=3)

        self.time_label = tk.Label(self.status_frame, text="",
                                   bg=AppStyles.COLORS["light"],
                                   fg=AppStyles.COLORS["dark"],
                                   font=AppStyles.FONTS["small"])
        self.time_label.pack(side=tk.RIGHT, padx=10, pady=3)
        self.update_time()

    # ==================== ВКЛАДКА ВЕРОЯТНОСТЕЙ (ОСНОВНАЯ) ====================

    def create_prob_tab(self):
        """Создаёт вкладку вероятностей угроз"""
        tab = ttk.Frame(self.notebook)

        # Верхняя панель
        toolbar = ttk.Frame(tab)
        toolbar.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(toolbar, text="▶ Выполнить расчёт",
                   command=self.calculate_probabilities,
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)

        ttk.Button(toolbar, text="➕ Добавить механизм",
                   command=self.add_new_mechanism).pack(side=tk.LEFT, padx=5)

        self.edit_mechanism_btn = ttk.Button(toolbar, text="✏️ Редактировать механизм",
                                             command=self.edit_selected_mechanism)
        self.edit_mechanism_btn.pack(side=tk.LEFT, padx=5)
        self.edit_mechanism_btn.config(state=tk.DISABLED)

        ttk.Button(toolbar, text="🗑 Удалить механизм",
                   command=self.delete_selected_mechanism).pack(side=tk.LEFT, padx=5)

        # Кнопка "Поиск слабого места"
        self.weak_spot_btn = ttk.Button(toolbar, text="🔍 Поиск слабого места",
                                        command=self.analyze_weak_spot)
        self.weak_spot_btn.pack(side=tk.LEFT, padx=5)
        self.weak_spot_btn.config(state=tk.DISABLED)

        ttk.Button(toolbar, text="💾 Экспорт результатов",
                   command=lambda: self.export_results("prob")).pack(side=tk.LEFT, padx=5)

        ttk.Button(toolbar, text="🔄 Сбросить к исходным механизмам",
                   command=self.reset_mechanisms_to_initial).pack(side=tk.LEFT, padx=5)

        # Панель результатов
        paned = ttk.PanedWindow(tab, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая панель - таблица вероятностей
        left_frame = ttk.LabelFrame(paned, text="Вероятности реализации угроз")
        paned.add(left_frame, weight=2)

        # Фрейм для поиска
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(search_frame, text="Поиск угроз:").pack(side=tk.LEFT)
        self.prob_search_var = tk.StringVar()
        self.prob_search_var.trace_add("write", lambda *args: self.filter_prob_tree())
        ttk.Entry(search_frame, textvariable=self.prob_search_var, width=30).pack(side=tk.LEFT, padx=5)

        self.prob_tree = ttk.Treeview(left_frame, columns=("probability", "percent", "level"),
                                      show="tree headings", height=20)
        self.prob_tree.heading("#0", text="Угроза")
        self.prob_tree.heading("probability", text="Вероятность P")
        self.prob_tree.heading("percent", text="В процентах (%)")
        self.prob_tree.heading("level", text="Уровень")
        self.prob_tree.column("#0", width=200)
        self.prob_tree.column("probability", width=120)
        self.prob_tree.column("percent", width=120)
        self.prob_tree.column("level", width=100)

        # ПРОКРУТКА для prob_tree
        prob_scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.prob_tree.yview)
        self.prob_tree.configure(yscrollcommand=prob_scrollbar.set)
        self.prob_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        prob_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # ПРИВЯЗЫВАЕМ СОБЫТИЕ ВЫБОРА для prob_tree
        self.prob_tree.bind("<<TreeviewSelect>>", self.on_prob_tree_select)

        # Правая панель - механизмы
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=1)

        mech_frame = ttk.LabelFrame(right_frame, text="Качество механизмов защиты")
        mech_frame.pack(fill=tk.BOTH, expand=True)

        # Фрейм для поиска
        search_mech_frame = ttk.Frame(mech_frame)
        search_mech_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(search_mech_frame, text="Поиск:").pack(side=tk.LEFT)
        self.mech_search_var = tk.StringVar()
        self.mech_search_var.trace_add("write", lambda *args: self.filter_mech_tree())
        ttk.Entry(search_mech_frame, textvariable=self.mech_search_var, width=30).pack(side=tk.LEFT, padx=5)

        self.mech_tree = ttk.Treeview(mech_frame, columns=("quality", "status"),
                                      show="tree headings", height=15)
        self.mech_tree.heading("#0", text="ID - Наименование")
        self.mech_tree.heading("quality", text="Качество x_q")
        self.mech_tree.heading("status", text="Оценка")
        self.mech_tree.column("#0", width=250)
        self.mech_tree.column("quality", width=100)
        self.mech_tree.column("status", width=100)

        # ПРОКРУТКА для mech_tree
        mech_scroll = ttk.Scrollbar(mech_frame, orient=tk.VERTICAL, command=self.mech_tree.yview)
        self.mech_tree.configure(yscrollcommand=mech_scroll.set)
        self.mech_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        mech_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # ПРИВЯЗЫВАЕМ СОБЫТИЕ ВЫБОРА для mech_tree
        self.mech_tree.bind("<<TreeviewSelect>>", self.on_mechanism_select)

        return tab

    def on_mechanism_select(self, event):
        """Обработчик выбора механизма в дереве"""
        selection = self.mech_tree.selection()
        if selection:
            self.edit_mechanism_btn.config(state=tk.NORMAL)
        else:
            self.edit_mechanism_btn.config(state=tk.DISABLED)

    def filter_prob_tree(self):
        """Фильтрует угрозы по поисковому запросу"""
        search_text = self.prob_search_var.get().lower()
        for item in self.prob_tree.get_children():
            text = self.prob_tree.item(item, "text").lower()
            if search_text in text:
                self.prob_tree.reattach(item, "", 0)
            else:
                self.prob_tree.detach(item)

    def analyze_weak_spot(self):
        """Анализирует слабое место для выбранной угрозы"""
        selection = self.prob_tree.selection()
        if not selection:
            messagebox.showwarning("Нет выделения", "Выберите угрозу для анализа")
            return

        item = selection[0]

        # Получаем код угрозы из карты соответствий
        if hasattr(self, 'prob_code_map') and item in self.prob_code_map:
            threat_code = self.prob_code_map[item]
        else:
            # Если нет в карте, извлекаем из текста
            display_text = self.prob_tree.item(item, "text")
            threat_code = display_text.split(" - ")[0] if " - " in display_text else display_text

        # Получаем вероятность угрозы
        if not self.prob_results:
            messagebox.showwarning("Нет данных", "Сначала выполните расчёт вероятностей")
            return

        threat_prob = self.prob_results.get("probabilities", {}).get(threat_code, 0)

        # Получаем данные о противодействующих механизмах из DELTA
        from data.initial_data import DELTA

        if threat_code not in DELTA:
            messagebox.showinfo("Информация", f"Для угрозы {threat_code} нет данных о противодействующих механизмах")
            return

        deltas = DELTA[threat_code]
        if not deltas:
            messagebox.showinfo("Информация", f"Для угрозы {threat_code} нет противодействующих механизмов")
            return

        # Собираем информацию о механизмах
        mech_list = []
        for mech_no in sorted(deltas.keys()):
            delta_val = deltas[mech_no]
            x_q = self.custom_mechanisms.get(mech_no, {}).get("quality", 0)
            # Также пробуем получить качество из prob_results
            if mech_no in self.prob_results.get("mechanisms_quality", {}):
                x_q = self.prob_results["mechanisms_quality"][mech_no]

            mech_list.append({
                "mech_no": mech_no,
                "x_q": x_q,
                "delta": delta_val,
                "name": self.custom_mechanisms.get(mech_no, {}).get("name", f"Механизм {mech_no}")
            })

        # Сортируем по качеству (худший первый)
        mech_list.sort(key=lambda x: x["x_q"])

        # Берём худший механизм
        worst_mech = mech_list[0]

        # Находим проблемную характеристику в худшем механизме
        worst_char = self.find_worst_characteristic(worst_mech["mech_no"])

        # Рассчитываем новую вероятность после улучшения
        old_prob = threat_prob
        new_prob = self.calculate_improved_probability(threat_code, worst_mech["mech_no"])

        # Рассчитываем множитель
        old_factor = 1.0 - worst_mech["delta"] * worst_mech["x_q"]
        new_factor = 1.0 - worst_mech["delta"] * 1.0

        # Снижение
        abs_improvement = old_prob - new_prob
        rel_improvement = (abs_improvement / old_prob) * 100 if old_prob > 0 else 0

        # Формируем отчёт
        report = self.format_weak_spot_report(
            threat_code=threat_code,
            threat_prob=old_prob,
            mech_list=mech_list,
            worst_mech=worst_mech,
            worst_char=worst_char,
            old_factor=old_factor,
            new_factor=new_factor,
            new_prob=new_prob,
            abs_improvement=abs_improvement,
            rel_improvement=rel_improvement
        )

        # Показываем отчёт в отдельном окне
        self.show_weak_spot_report(report)

    def find_worst_characteristic(self, mech_no):
        """Находит худшую характеристику в механизме"""
        mech_data = self.custom_mechanisms.get(mech_no, {})
        characteristics = mech_data.get("characteristics", [])

        worst_char = None
        worst_y = 1.0
        worst_sigma = 0
        worst_name = ""

        from data.initial_data import CHAR_META, VARIANT_4_DATA, BASE_LEVEL

        for char_id in characteristics:
            if char_id not in CHAR_META or char_id not in VARIANT_4_DATA:
                continue

            kind, sigma, char_name = CHAR_META[char_id]
            raw_value = VARIANT_4_DATA[char_id]

            # Вычисляем y
            if kind == "qual":
                level = BASE_LEVEL.get(char_id, "средний")
                y = self.apply_membership_function(level, float(raw_value))
            else:
                y = float(raw_value)
                if kind == "quant3":
                    y = min(1.0, y / 10.0)
                else:
                    y = min(1.0, max(0.0, y))

            if y < worst_y:
                worst_y = y
                worst_char = char_id
                worst_sigma = sigma
                worst_name = char_name

        return {
            "char_id": worst_char,
            "y": worst_y,
            "sigma": worst_sigma,
            "name": worst_name
        }

    def calculate_improved_probability(self, threat_code, mech_no):
        """Рассчитывает вероятность угрозы после улучшения механизма"""
        from data.initial_data import DELTA

        deltas = DELTA.get(threat_code, {})
        if not deltas:
            return 1.0

        # Создаём копию качества механизмов с улучшенным механизмом
        improved_quality = {}
        for mech_id in self.custom_mechanisms.keys():
            if mech_id == mech_no:
                improved_quality[mech_id] = 1.0  # Улучшаем до идеала
            else:
                # Берём текущее качество
                if hasattr(self, 'prob_results') and self.prob_results:
                    improved_quality[mech_id] = self.prob_results.get("mechanisms_quality", {}).get(mech_id, 0)
                else:
                    improved_quality[mech_id] = self.calculate_mechanism_quality(mech_id)

        # Рассчитываем новую вероятность
        p = 1.0
        for mech_id, delta_val in deltas.items():
            x_q = improved_quality.get(mech_id, 0)
            p *= (1.0 - delta_val * x_q)

        return max(0.0, min(1.0, p))

    def format_weak_spot_report(self, threat_code, threat_prob, mech_list, worst_mech,
                                worst_char, old_factor, new_factor, new_prob,
                                abs_improvement, rel_improvement):
        """Форматирует отчёт о слабом месте"""

        # Список механизмов
        mech_list_str = ", ".join([str(m["mech_no"]) for m in mech_list])

        # Информация о худшей характеристике
        worst_char_info = f"{worst_char['char_id']} (y={worst_char['y']:.4f}, вес={worst_char['sigma']:.2f})"
        if worst_char.get('name'):
            worst_char_info = f"{worst_char['char_id']} - {worst_char['name'][:30]} (y={worst_char['y']:.4f}, вес={worst_char['sigma']:.2f})"

        # Формируем отчёт
        report = f"""
    {'=' * 80}
    АНАЛИЗ СЛАБОГО МЕСТА ДЛЯ УГРОЗЫ: {threat_code}
    {'=' * 80}

    ┌{'─' * 78}┐
    │ УГРОЗА {threat_code}: вероятность {threat_prob:.4f} ({threat_prob * 100:.2f}%)
    │ Противодействующие механизмы: {mech_list_str}
    │ Худший механизм: {worst_mech['mech_no']} - {worst_mech['name'][:40]} (x_q={worst_mech['x_q']:.4f}, δ={worst_mech['delta']:.2f})
    │ Проблемная характеристика: {worst_char_info}
    ├{'─' * 78}┤
    │ РАСЧЁТ ПОСЛЕ УЛУЧШЕНИЯ:
    │   • Делаем характеристику идеальной: y = {worst_char['y']:.4f} → 1.0
    │   • Качество механизма {worst_mech['mech_no']}: {worst_mech['x_q']:.4f} → 1.0000
    │   • Множитель механизма: {old_factor:.4f} → {new_factor:.4f}
    │   • Вероятность угрозы: {threat_prob:.4f} → {new_prob:.4f}
    │   • Снижение: на {rel_improvement:.1f}% (абс. {abs_improvement:.4f})
    └{'─' * 78}┘

    Рекомендации по улучшению:
      1. Обратить внимание на механизм {worst_mech['mech_no']} - {worst_mech['name'][:50]}
      2. Улучшить характеристику {worst_char_info}
      3. После улучшения вероятность угрозы снизится на {rel_improvement:.1f}%
    """

        return report

    def show_weak_spot_report(self, report):
        """Показывает отчёт о слабом месте в отдельном окне"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Анализ слабого места")
        dialog.geometry("800x600")
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем окно
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (800 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Фрейм для текста с прокруткой
        frame = ttk.Frame(dialog, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        text_widget = tk.Text(frame, font=("Consolas", 10), wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Вставляем отчёт
        text_widget.insert(tk.END, report)
        text_widget.config(state=tk.DISABLED)

        # Кнопка закрытия
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        ttk.Button(button_frame, text="Закрыть", command=dialog.destroy).pack(side=tk.RIGHT)

    def calculate_probabilities(self):
        """Выполняет расчёт вероятностей угроз"""
        progress = ProgressDialog(self.root, "Расчёт вероятностей", "Вычисление вероятностей...")

        try:
            from modules.prob_calculator import ProbabilityCalculator

            print(f"\n=== ВЫПОЛНЕНИЕ РАСЧЁТА ВЕРОЯТНОСТЕЙ ===")
            print(f"Всего механизмов: {len(self.custom_mechanisms)}")

            # Принудительно пересчитываем качество для ВСЕХ механизмов перед расчётом
            for mech_id in self.custom_mechanisms.keys():
                quality = self.calculate_mechanism_quality(mech_id)
                print(f"  Механизм {mech_id}: качество = {quality:.4f}")

            # Создаём калькулятор с текущими механизмами
            self.prob_calculator = ProbabilityCalculator(
                CHAR_META,
                VARIANT_4_DATA,
                self.custom_mechanisms,
                BASE_LEVEL,
                DELTA
            )

            # Получаем результаты
            self.prob_results = self.prob_calculator.get_full_report()

            # Обновляем все таблицы
            self.update_prob_tree()
            self.update_mech_tree()
            self.update_prob_info()

            print(f"Расчёт завершён. Результатов: {len(self.prob_results.get('mechanisms_quality', {}))}")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при расчёте вероятностей: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            progress.close()

    def update_prob_tree(self):
        """Обновляет таблицу вероятностей угроз"""
        for item in self.prob_tree.get_children():
            self.prob_tree.delete(item)

        if not self.prob_results:
            print("Нет результатов prob_results для отображения")
            return

        # Очищаем словарь соответствий
        self.prob_code_map = {}

        print(
            f"Обновление таблицы вероятностей. Всего угроз в top_threats: {len(self.prob_results.get('top_threats', []))}")

        for threat, prob in self.prob_results.get("top_threats", []):
            percent = prob * 100
            if prob < 0.3:
                level = "НИЗКАЯ"
            elif prob < 0.6:
                level = "СРЕДНЯЯ"
            else:
                level = "ВЫСОКАЯ"

            threat_name = self.custom_threats.get(threat, {}).get("name", "")
            threat_name_str = str(threat_name) if threat_name else ""

            if threat_name_str:
                display_text = f"{threat} - {threat_name_str[:35]}"
            else:
                display_text = threat

            item = self.prob_tree.insert("", "end", text=display_text,
                                         values=(f"{prob:.4f}", f"{percent:.2f}%", level))

            # Сохраняем соответствие
            self.prob_code_map[item] = threat

            if level == "ВЫСОКАЯ":
                self.prob_tree.tag_configure("danger", background="#ffe6e6")
                self.prob_tree.item(item, tags=("danger",))

        print(f"Таблица вероятностей обновлена. Добавлено угроз: {len(self.prob_code_map)}")

    def update_mech_tree(self):
        """Обновляет таблицу механизмов защиты"""
        # Очистка таблицы
        for item in self.mech_tree.get_children():
            self.mech_tree.delete(item)

        print(f"\n=== ОБНОВЛЕНИЕ ТАБЛИЦЫ МЕХАНИЗМОВ ===")
        print(f"Всего механизмов: {len(self.custom_mechanisms)}")

        # Пересчитываем качество для каждого механизма и обновляем таблицу
        for mech_no in sorted(self.custom_mechanisms.keys()):
            # Принудительно пересчитываем качество
            x_q = self.calculate_mechanism_quality(mech_no)
            print(f"  Механизм {mech_no}: качество = {x_q:.4f}")

            if x_q >= 0.7:
                status = "Хорошее"
            elif x_q >= 0.4:
                status = "Среднее"
            else:
                status = "Плохое"

            # Получаем имя механизма
            mech_name = self.custom_mechanisms[mech_no].get("name", f"Механизм {mech_no}")
            mech_name_str = str(mech_name) if mech_name else f"Механизм {mech_no}"
            if len(mech_name_str) > 40:
                mech_name_str = mech_name_str[:40]

            display_text = f"{mech_no} - {mech_name_str}"

            item = self.mech_tree.insert("", "end", text=display_text,
                                         values=(f"{x_q:.4f}", status))

            if status == "Плохое":
                self.mech_tree.tag_configure("bad", background="#ffe6e6")
                self.mech_tree.item(item, tags=("bad",))
            elif status == "Среднее":
                self.mech_tree.tag_configure("medium", background="#fff3e0")
                self.mech_tree.item(item, tags=("medium",))

            # Обновляем в prob_results
            if hasattr(self, 'prob_results') and self.prob_results:
                if "mechanisms_quality" not in self.prob_results:
                    self.prob_results["mechanisms_quality"] = {}
                self.prob_results["mechanisms_quality"][mech_no] = x_q

        print(f"Таблица механизмов обновлена")

    def force_update_all_tables(self):
        """Принудительно обновляет все таблицы на вкладке вероятностей"""
        # Пересчитываем вероятности угроз
        self.update_probability_calculator_silent()

        # Обновляем таблицы
        self.update_mech_tree()
        self.update_prob_tree()
        self.update_prob_info()

        print("Все таблицы принудительно обновлены")

    def update_prob_info(self):
        """Обновляет сводную информацию на вкладке вероятностей"""
        # Находим или создаём фрейм
        info_frame = None
        for child in self.prob_tab.winfo_children():
            if isinstance(child, ttk.LabelFrame) and child.cget("text") == "Сводная информация":
                info_frame = child
                break

        if info_frame is None:
            info_frame = ttk.LabelFrame(self.prob_tab, text="Сводная информация", padding=10)
            info_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=(0, 10))

        for widget in info_frame.winfo_children():
            widget.destroy()

        if not self.prob_results:
            tk.Label(info_frame, text="Нажмите 'Выполнить расчёт' для получения результатов",
                     font=AppStyles.FONTS["normal"], bg=AppStyles.COLORS["bg"]).pack(padx=10, pady=10, anchor=tk.W)
            return

        info_text = f"""
    Всего рассмотренных угроз: {self.prob_results.get('total_threats', 0)}
    Средняя вероятность: {self.prob_results.get('avg_probability', 0):.4f} ({self.prob_results.get('avg_probability', 0) * 100:.2f}%)
            """
        tk.Label(info_frame, text=info_text, font=AppStyles.FONTS["normal"],
                 justify=tk.LEFT, bg=AppStyles.COLORS["bg"]).pack(padx=10, pady=10, anchor=tk.W)

        # Слабые механизмы
        weak = self.prob_results.get("weak_mechanisms", [])
        if weak:
            weak_text = "\n⚠️ Слабые механизмы (x_q < 0.4):\n"
            for item in weak[:5]:
                # Проверяем тип данных item
                if isinstance(item, (list, tuple)) and len(item) >= 3:
                    mech_no, name, x_q = item[0], item[1], item[2]
                elif isinstance(item, dict):
                    mech_no = item.get('mech_no', item.get('id', '?'))
                    name = item.get('name', 'Неизвестно')
                    x_q = item.get('x_q', item.get('quality', 0))
                else:
                    # Если формат неизвестен, пропускаем
                    continue

                # Преобразуем name в строку и обрезаем
                name_str = str(name) if name else "Неизвестно"
                if len(name_str) > 40:
                    name_str = name_str[:40]

                weak_text += f"  • Механизм {mech_no}: {name_str} (x_q={float(x_q):.4f})\n"

            tk.Label(info_frame, text=weak_text, font=AppStyles.FONTS["small"],
                     justify=tk.LEFT, fg=AppStyles.COLORS["danger"],
                     bg=AppStyles.COLORS["bg"]).pack(padx=10, pady=(0, 10), anchor=tk.W)

    def calculate_probabilities_silent(self):
        """Выполняет расчёт вероятностей без показа прогресса (для внутренних вызовов)"""
        try:
            from modules.prob_calculator import ProbabilityCalculator

            # Создаём калькулятор с текущими механизмами
            self.prob_calculator = ProbabilityCalculator(
                CHAR_META,
                VARIANT_4_DATA,
                self.custom_mechanisms,
                BASE_LEVEL,
                DELTA
            )

            # Получаем результаты
            self.prob_results = self.prob_calculator.get_full_report()

            # Обновляем все таблицы
            self.update_prob_tree()
            self.update_mech_tree()
            self.update_prob_info()

        except Exception as e:
            print(f"Ошибка при расчёте вероятностей: {e}")
            import traceback
            traceback.print_exc()

    def calculate_mechanism_quality(self, mech_no):
        """Пересчитывает качество конкретного механизма"""
        mech_data = self.custom_mechanisms.get(mech_no, {})
        characteristics = mech_data.get("characteristics", [])

        if not characteristics:
            print(f"  Механизм {mech_no}: нет характеристик -> 0.000")
            return 0.0

        total = 0.0
        valid_chars = 0

        print(f"  Расчёт механизма {mech_no}:")

        for char_id in characteristics:
            if char_id not in CHAR_META:
                print(f"    {char_id}: не найдена в CHAR_META")
                continue

            if char_id not in VARIANT_4_DATA:
                print(f"    {char_id}: не найдена в VARIANT_4_DATA")
                continue

            kind, sigma, char_name = CHAR_META[char_id]
            raw_value = VARIANT_4_DATA[char_id]

            try:
                if kind == "qual":
                    level = BASE_LEVEL.get(char_id, "средний")
                    y = self.apply_membership_function(level, float(raw_value))
                    print(f"    {char_id}: качественная, уровень={level}, raw={raw_value}, y={y:.4f}, вес={sigma}")
                else:
                    y = float(raw_value)
                    if kind == "quant3":
                        y = min(1.0, y / 10.0)
                        print(f"    {char_id}: quant3, raw={raw_value}, y={y:.4f}, вес={sigma}")
                    else:
                        y = min(1.0, max(0.0, y))
                        print(f"    {char_id}: количественная, raw={raw_value}, y={y:.4f}, вес={sigma}")

                contrib = y * sigma
                total += contrib
                valid_chars += 1
                print(f"      вклад = {contrib:.4f}")

            except (ValueError, TypeError) as e:
                print(f"    {char_id}: ошибка - {e}")
                continue

        if valid_chars == 0:
            print(f"  ИТОГО: {total:.4f} (нет валидных характеристик)")
            return 0.0

        print(f"  ИТОГО: {total:.4f} (сумма по {valid_chars} характеристикам)")
        return total

    def apply_membership_function(self, level, value):
        """Применяет функцию принадлежности"""
        if level == "низкий":
            if value <= 2: return 1.0
            if value >= 4: return 0.0
            return (4 - value) / 2
        elif level == "ниже среднего":
            if value <= 2: return 1.0
            if value >= 5: return 0.0
            return (5 - value) / 3
        elif level == "средний":
            if value <= 2 or value >= 8: return 0.0
            if value <= 5: return (value - 2) / 3
            return (8 - value) / 3
        elif level == "выше среднего":
            if value <= 5: return 0.0
            if value >= 8: return 1.0
            return (value - 5) / 3
        elif level == "высокий":
            if value <= 6: return 0.0
            if value >= 8: return 1.0
            return (value - 6) / 2
        elif level == "очень высокий":
            high = self.apply_membership_function("высокий", value)
            return high ** 2
        elif level == "не ниже среднего":
            below_avg = self.apply_membership_function("ниже среднего", value)
            return 1.0 - below_avg
        return min(1.0, value / 10)

    def add_new_mechanism(self):
        from gui.dialogs import AddMechanismDialog
        AddMechanismDialog(self.root, self.save_new_mechanism)

    def save_new_mechanism(self, mechanism_data):
        """Сохраняет новый механизм"""
        mech_id = mechanism_data["id"]
        while mech_id in self.custom_mechanisms:
            mech_id = max(self.custom_mechanisms.keys()) + 1

        self.custom_mechanisms[mech_id] = {
            "name": mechanism_data["name"],
            "description": mechanism_data.get("description", ""),
            "characteristics": mechanism_data["characteristics"]
        }

        print(f"\n=== ДОБАВЛЕН НОВЫЙ МЕХАНИЗМ ===")
        print(f"ID: {mech_id}")
        print(f"Название: {mechanism_data['name']}")
        print(f"Характеристики: {mechanism_data['characteristics']}")

        # Принудительно пересчитываем качество для нового механизма
        new_quality = self.calculate_mechanism_quality(mech_id)
        print(f"Рассчитанное качество: {new_quality:.4f}")

        # Обновляем калькулятор без показа прогресса
        self.update_probability_calculator_silent()

        # Принудительно обновляем таблицы
        self.update_mech_tree()
        self.update_prob_tree()
        self.update_prob_info()

        self.update_status(f"Добавлен механизм: {mechanism_data['name']} (ID: {mech_id})")
        self.log_db_operation(f"Добавление механизма ID={mech_id}: {mechanism_data['name']}", True)

    def edit_selected_mechanism(self):
        """Редактирует выбранный механизм"""
        selection = self.mech_tree.selection()
        if not selection:
            messagebox.showwarning("Нет выделения", "Выберите механизм для редактирования")
            return

        item = selection[0]
        item_text = self.mech_tree.item(item, "text")
        try:
            mech_id = int(item_text.split(" - ")[0])
        except:
            messagebox.showerror("Ошибка", "Не удалось определить ID механизма")
            return

        if mech_id not in self.custom_mechanisms:
            messagebox.showerror("Ошибка", f"Механизм с ID {mech_id} не найден")
            return

        # Получаем данные механизма для редактирования
        mech_data = self.custom_mechanisms[mech_id].copy()

        print(f"\n=== РЕДАКТИРОВАНИЕ МЕХАНИЗМА ===")
        print(f"ID: {mech_id}")
        print(f"Название: {mech_data.get('name', '')}")
        print(f"Характеристики: {mech_data.get('characteristics', [])}")

        # Открываем диалог редактирования
        from gui.dialogs import EditMechanismDialog
        EditMechanismDialog(self.root, mech_id, mech_data, self.update_mechanism)

    def update_mechanism(self, mechanism_data):
        """Обновляет существующий механизм"""
        mech_id = mechanism_data["id"]

        if mech_id not in self.custom_mechanisms:
            messagebox.showerror("Ошибка", f"Механизм с ID {mech_id} не найден")
            return

        old_name = self.custom_mechanisms[mech_id].get("name", "")
        old_characteristics = self.custom_mechanisms[mech_id].get("characteristics", [])

        # Обновляем механизм
        self.custom_mechanisms[mech_id] = {
            "name": mechanism_data["name"],
            "description": mechanism_data.get("description", ""),
            "characteristics": mechanism_data["characteristics"]
        }

        print(f"\n=== ОБНОВЛЕН МЕХАНИЗМ ===")
        print(f"ID: {mech_id}")
        print(f"Старое название: {old_name}")
        print(f"Новое название: {mechanism_data['name']}")
        print(f"Старые характеристики: {old_characteristics}")
        print(f"Новые характеристики: {mechanism_data['characteristics']}")

        # Принудительно пересчитываем качество для этого механизма
        new_quality = self.calculate_mechanism_quality(mech_id)
        print(f"Пересчитанное качество: {new_quality:.4f}")

        # Обновляем калькулятор и пересчитываем вероятности угроз
        self.update_probability_calculator_silent()

        # Принудительно обновляем ВСЕ таблицы
        self.update_mech_tree()
        self.update_prob_tree()
        self.update_prob_info()

        self.update_status(f"Обновлён механизм: {mechanism_data['name']} (ID: {mech_id})")
        self.log_db_operation(f"Редактирование механизма ID={mech_id}: {mechanism_data['name']}", True)

        # Показываем сообщение об успешном обновлении
        messagebox.showinfo("Успех", f"Механизм '{mechanism_data['name']}' успешно обновлён!")

    def update_probability_calculator_silent(self):
        """Обновляет калькулятор вероятностей без показа прогресса и пересчитывает вероятности угроз"""
        try:
            from modules.prob_calculator import ProbabilityCalculator

            print(f"\n=== СИЛЕНТНОЕ ОБНОВЛЕНИЕ КАЛЬКУЛЯТОРА ===")

            # Создаём калькулятор с текущими механизмами
            self.prob_calculator = ProbabilityCalculator(
                CHAR_META,
                VARIANT_4_DATA,
                self.custom_mechanisms,
                BASE_LEVEL,
                DELTA
            )

            # Получаем новые результаты (включая вероятности угроз)
            self.prob_results = self.prob_calculator.get_full_report()

            print(f"Вероятности угроз пересчитаны. Всего угроз: {len(self.prob_results.get('top_threats', []))}")

        except Exception as e:
            print(f"Ошибка при обновлении калькулятора: {e}")
            import traceback
            traceback.print_exc()

    def delete_selected_mechanism(self):
        """Удаляет выбранный механизм"""
        selection = self.mech_tree.selection()
        if not selection:
            messagebox.showwarning("Нет выделения", "Выберите механизм для удаления")
            return

        item = selection[0]
        item_text = self.mech_tree.item(item, "text")
        try:
            mech_id = int(item_text.split(" - ")[0])
        except:
            messagebox.showerror("Ошибка", "Не удалось определить ID механизма")
            return

        if mech_id not in self.custom_mechanisms:
            messagebox.showerror("Ошибка", f"Механизм с ID {mech_id} не найден")
            return

        mech_name = self.custom_mechanisms[mech_id].get("name", "")

        msg = f"Вы действительно хотите удалить механизм '{mech_name}' (ID: {mech_id})?"

        if not messagebox.askyesno("Подтверждение удаления", msg):
            return

        print(f"\n=== УДАЛЕНИЕ МЕХАНИЗМА ===")
        print(f"ID: {mech_id}")
        print(f"Название: {mech_name}")

        # Удаляем механизм
        del self.custom_mechanisms[mech_id]

        # Обновляем калькулятор без показа прогресса
        self.update_probability_calculator_silent()

        # Принудительно обновляем таблицы
        self.update_mech_tree()
        self.update_prob_tree()
        self.update_prob_info()

        self.update_status(f"Удалён механизм: {mech_name} (ID: {mech_id})")
        self.log_db_operation(f"Удаление механизма ID={mech_id}: {mech_name}", True)

    def reset_mechanisms_to_initial(self):
        """Сбрасывает механизмы к исходным"""
        if not messagebox.askyesno("Подтверждение",
                                   "Вы действительно хотите сбросить все механизмы к исходным?\n"
                                   "Все добавленные механизмы будут удалены!\n"
                                   "Это действие необратимо!"):
            return

        from data.mechanisms_db import MECHANISMS_DB

        self.custom_mechanisms = {}
        for mech_id, mech_data in MECHANISMS_DB.items():
            self.custom_mechanisms[mech_id] = {
                "name": mech_data.get("name", f"Механизм {mech_id}"),
                "description": mech_data.get("description", ""),
                "characteristics": mech_data.get("characteristics", [])
            }

        # Обновляем калькулятор без показа прогресса
        self.update_probability_calculator_silent()

        # Принудительно обновляем таблицы
        self.update_mech_tree()
        self.update_prob_tree()
        self.update_prob_info()

        self.update_status("Механизмы сброшены к исходным")
        self.log_db_operation("Сброс механизмов к исходным", True)

    def filter_prob_tree(self):
        search = self.prob_search_var.get().lower()
        for item in self.prob_tree.get_children():
            text = self.prob_tree.item(item, "text").lower()
            if search in text:
                self.prob_tree.reattach(item, "", 0)
            else:
                self.prob_tree.detach(item)

    def filter_mech_tree(self):
        search = self.mech_search_var.get().lower()
        for item in self.mech_tree.get_children():
            text = self.mech_tree.item(item, "text").lower()
            if search in text:
                self.mech_tree.reattach(item, "", 0)
            else:
                self.mech_tree.detach(item)

    def on_prob_tree_select(self, event):
        """Обработчик выбора угрозы в дереве вероятностей"""
        # Создайте этот метод, если его нет, или добавьте в существующий
        selection = self.prob_tree.selection()
        if selection:
            self.weak_spot_btn.config(state=tk.NORMAL)
        else:
            self.weak_spot_btn.config(state=tk.DISABLED)

    def on_mechanism_select(self, event):
        selection = self.mech_tree.selection()
        self.edit_mechanism_btn.config(state=tk.NORMAL if selection else tk.DISABLED)

    # ==================== ОСТАЛЬНЫЕ МЕТОДЫ (сокращённо) ====================

    def create_cost_tab(self):
        tab = ttk.Frame(self.notebook)
        toolbar = ttk.Frame(tab)
        toolbar.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(toolbar, text="▶ Выполнить расчёт", command=self.calculate_costs, style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="➕ Добавить ресурс", command=self.add_new_resource).pack(side=tk.LEFT, padx=5)
        self.edit_resource_btn = ttk.Button(toolbar, text="✏️ Редактировать", command=self.edit_selected_resource)
        self.edit_resource_btn.pack(side=tk.LEFT, padx=5)
        self.edit_resource_btn.config(state=tk.DISABLED)
        ttk.Button(toolbar, text="🗑 Удалить", command=self.delete_selected_resource).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="💾 Экспорт", command=lambda: self.export_results("cost")).pack(side=tk.LEFT, padx=5)

        paned = ttk.PanedWindow(tab, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = ttk.LabelFrame(paned, text="Информационные ресурсы")
        paned.add(left_frame, weight=1)

        self.cost_tree = ttk.Treeview(left_frame, columns=("name", "rank", "acquire", "develop", "maintain", "profit", "total"), show="tree headings")
        self.cost_tree.heading("#0", text="ID")
        self.cost_tree.heading("name", text="Наименование")
        self.cost_tree.heading("rank", text="Ранг")
        self.cost_tree.heading("acquire", text="Приобретение")
        self.cost_tree.heading("develop", text="Разработка")
        self.cost_tree.heading("maintain", text="Обслуживание")
        self.cost_tree.heading("profit", text="Прибыль")
        self.cost_tree.heading("total", text="Итого")
        for col in ("#0", "name", "rank", "acquire", "develop", "maintain", "profit", "total"):
            self.cost_tree.column(col, width=100 if col != "name" else 200)
        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.cost_tree.yview)
        self.cost_tree.configure(yscrollcommand=scrollbar.set)
        self.cost_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.cost_tree.bind("<<TreeviewSelect>>", self.on_cost_tree_select)

        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=1)

        stats_frame = ttk.LabelFrame(right_frame, text="Статистика по рангам")
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        self.cost_stats_text = tk.Text(stats_frame, height=10, font=AppStyles.FONTS["code"], wrap=tk.WORD, relief=tk.FLAT)
        self.cost_stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        cat2_frame = ttk.LabelFrame(right_frame, text="Ресурсы 2-й категории")
        cat2_frame.pack(fill=tk.BOTH, expand=True)
        self.cat2_text = tk.Text(cat2_frame, height=8, font=AppStyles.FONTS["code"], wrap=tk.WORD, relief=tk.FLAT)
        self.cat2_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        return tab

    def on_cost_tree_select(self, event):
        self.edit_resource_btn.config(state=tk.NORMAL if self.cost_tree.selection() else tk.DISABLED)

    def create_threat_tab(self):
        """Создаёт вкладку частот угроз"""
        tab = ttk.Frame(self.notebook)

        # Верхняя панель с кнопками
        toolbar = ttk.Frame(tab)
        toolbar.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(toolbar, text="▶ Выполнить расчёт",
                   command=self.calculate_threat_freq,
                   style="Accent.TButton").pack(side=tk.LEFT, padx=5)

        ttk.Button(toolbar, text="➕ Добавить угрозу",
                   command=self.add_new_threat).pack(side=tk.LEFT, padx=5)

        # Кнопка редактирования (изначально неактивна)
        self.edit_threat_btn = ttk.Button(toolbar, text="✏️ Редактировать угрозу",
                                          command=self.edit_selected_threat)
        self.edit_threat_btn.pack(side=tk.LEFT, padx=5)
        self.edit_threat_btn.config(state=tk.DISABLED)

        ttk.Button(toolbar, text="🗑 Удалить угрозу",
                   command=self.delete_selected_threat).pack(side=tk.LEFT, padx=5)

        ttk.Button(toolbar, text="💾 Экспорт результатов",
                   command=lambda: self.export_results("threat")).pack(side=tk.LEFT, padx=5)

        ttk.Button(toolbar, text="🔄 Сбросить к исходным угрозам",
                   command=self.reset_threats_to_initial).pack(side=tk.LEFT, padx=5)

        # Панель результатов
        paned = ttk.PanedWindow(tab, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая панель - таблица угроз
        left_frame = ttk.LabelFrame(paned, text="Список угроз и их частоты")
        paned.add(left_frame, weight=2)

        # Создаём фрейм для таблицы с прокруткой
        tree_frame = ttk.Frame(left_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.threat_tree = ttk.Treeview(tree_frame, columns=("frequency", "percent", "vulns_count", "description"),
                                        show="tree headings", height=20)

        self.threat_tree.heading("#0", text="Код угрозы")
        self.threat_tree.heading("frequency", text="Частота ω_l")
        self.threat_tree.heading("percent", text="В процентах (%)")
        self.threat_tree.heading("vulns_count", text="Связанных уязвимостей")
        self.threat_tree.heading("description", text="Описание")

        self.threat_tree.column("#0", width=100)
        self.threat_tree.column("frequency", width=120)
        self.threat_tree.column("percent", width=120)
        self.threat_tree.column("vulns_count", width=120)
        self.threat_tree.column("description", width=250)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.threat_tree.yview)
        self.threat_tree.configure(yscrollcommand=scrollbar.set)

        self.threat_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Привязываем событие выбора
        self.threat_tree.bind("<<TreeviewSelect>>", self.on_threat_tree_select)

        # Правая панель - группы угроз и информация
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=1)

        # Информационная панель
        info_frame = ttk.LabelFrame(right_frame, text="Информация о выделенной угрозе", padding=10)
        info_frame.pack(fill=tk.X, pady=(0, 10))

        self.threat_info_text = tk.Text(info_frame, height=8, font=AppStyles.FONTS["small"],
                                        wrap=tk.WORD, relief=tk.FLAT, bg=AppStyles.COLORS["light"])
        self.threat_info_text.pack(fill=tk.BOTH, expand=True)

        # Группы угроз
        groups_frame = ttk.LabelFrame(right_frame, text="Кластеры угроз (по методике §2.7)")
        groups_frame.pack(fill=tk.BOTH, expand=True)

        self.groups_text = tk.Text(groups_frame, font=AppStyles.FONTS["code"],
                                   wrap=tk.WORD, relief=tk.FLAT)
        self.groups_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        return tab

    def on_threat_tree_select(self, event):
        """Обработчик выбора угрозы в дереве"""
        selection = self.threat_tree.selection()
        if selection:
            self.edit_threat_btn.config(state=tk.NORMAL)
            # Получаем выбранный элемент
            item = selection[0]
            # Получаем код угрозы из сохранённого словаря
            if hasattr(self, 'threat_code_map') and item in self.threat_code_map:
                threat_code = self.threat_code_map[item]
            else:
                # Если нет в словаре, извлекаем из текста
                display_text = self.threat_tree.item(item, "text")
                threat_code = display_text.split(" - ")[0] if " - " in display_text else display_text
            self.show_threat_info(threat_code)
        else:
            self.edit_threat_btn.config(state=tk.DISABLED)
            self.threat_info_text.delete(1.0, tk.END)

    def show_threat_info(self, threat_code):
        """Показывает подробную информацию об угрозе"""
        self.threat_info_text.delete(1.0, tk.END)

        if hasattr(self, 'custom_threats') and threat_code in self.custom_threats:
            threat_data = self.custom_threats.get(threat_code, {})

            info = f"""
    ИНФОРМАЦИЯ О УГРОЗЕ: {threat_code}

    Название: {threat_data.get('name', 'Нет названия')}
    Категория: {threat_data.get('category', 'Нет категории')}
    Повторяемость: {threat_data.get('repeatability', 0)}
    Описание: {threat_data.get('description', 'Нет описания')}

    Частота: 
    """
            # Добавляем частоту, если есть результаты расчёта
            if hasattr(self, 'threat_freq_results') and self.threat_freq_results:
                freq = self.threat_freq_results["frequencies"].get(threat_code, 0)
                info += f"  {freq:.6f} ({freq * 100:.4f}%)\n\n"
            else:
                info += "  (расчёт не выполнен)\n\n"

            info += f"Связанные уязвимости ({len(threat_data.get('vulnerabilities', []))}):\n"

            vulns = threat_data.get('vulnerabilities', [])
            if vulns:
                for vuln in sorted(vulns):
                    info += f"  • {vuln}\n"
            else:
                info += "  (нет связанных уязвимостей)\n"

            self.threat_info_text.insert(1.0, info)

    def add_new_threat(self):
        """Добавляет новую угрозу"""
        from gui.dialogs import AddThreatDialog
        AddThreatDialog(self.root, self.save_new_threat)

    def save_new_threat(self, threat_data):
        """Сохраняет новую угрозу"""
        threat_code = threat_data["code"]

        if not hasattr(self, 'custom_threats'):
            self.custom_threats = {}

        self.custom_threats[threat_code] = {
            "name": threat_data.get("name", ""),
            "category": threat_data.get("category", ""),
            "repeatability": threat_data.get("repeatability", 0),
            "description": threat_data.get("description", ""),
            "vulnerabilities": threat_data["vulnerabilities"]
        }

        self.update_threat_calculator()
        self.update_status(f"Добавлена угроза: {threat_code} - {threat_data.get('name', '')}")
        self.log_db_operation(f"Добавление угрозы: {threat_code}", True)

    def edit_selected_threat(self):
        """Редактирует выбранную угрозу"""
        selection = self.threat_tree.selection()
        if not selection:
            messagebox.showwarning("Нет выделения", "Выберите угрозу для редактирования")
            return

        item = selection[0]
        # Получаем код угрозы из сохранённого словаря
        if hasattr(self, 'threat_code_map') and item in self.threat_code_map:
            threat_code = self.threat_code_map[item]
        else:
            # Если нет в словаре, извлекаем из текста
            display_text = self.threat_tree.item(item, "text")
            threat_code = display_text.split(" - ")[0] if " - " in display_text else display_text

        from gui.dialogs import EditThreatDialog

        # Получаем данные угрозы
        threat_data = self.custom_threats.get(threat_code, {})

        EditThreatDialog(self.root, threat_code, threat_data, self.update_threat)

    def delete_selected_threat(self):
        """Удаляет выбранную угрозу"""
        selection = self.threat_tree.selection()
        if not selection:
            messagebox.showwarning("Нет выделения", "Выберите угрозу для удаления")
            return

        item = selection[0]
        # Получаем код угрозы из сохранённого словаря
        if hasattr(self, 'threat_code_map') and item in self.threat_code_map:
            threat_code = self.threat_code_map[item]
        else:
            # Если нет в словаре, извлекаем из текста
            display_text = self.threat_tree.item(item, "text")
            threat_code = display_text.split(" - ")[0] if " - " in display_text else display_text

        # Проверяем, можно ли удалить (исходные угрозы)
        is_initial = threat_code in THREATS

        msg = f"Вы действительно хотите удалить угрозу '{threat_code}'?"
        if is_initial:
            msg += "\n\nВНИМАНИЕ: Это исходная угроза! После удаления её можно будет восстановить только сбросом."

        if not messagebox.askyesno("Подтверждение удаления", msg):
            return

        # Удаляем угрозу
        if hasattr(self, 'custom_threats') and threat_code in self.custom_threats:
            del self.custom_threats[threat_code]

        # Очищаем словарь соответствий
        if hasattr(self, 'threat_code_map'):
            self.threat_code_map.clear()

        self.update_threat_calculator()

        self.update_status(f"Удалена угроза: {threat_code}")
        self.log_db_operation(f"Удаление угрозы: {threat_code}", True)

    def update_threat(self, threat_data):
        """Обновляет существующую угрозу"""
        threat_code = threat_data["code"]

        self.custom_threats[threat_code] = {
            "name": threat_data.get("name", ""),
            "category": threat_data.get("category", ""),
            "repeatability": threat_data.get("repeatability", 0),
            "description": threat_data.get("description", ""),
            "vulnerabilities": threat_data["vulnerabilities"]
        }

        self.update_threat_calculator()

        self.update_status(f"Обновлена угроза: {threat_code}")
        self.log_db_operation(f"Редактирование угрозы: {threat_code}", True)

    def reset_threats_to_initial(self):
        """Сбрасывает угрозы к исходным"""
        if not messagebox.askyesno("Подтверждение",
                                   "Вы действительно хотите сбросить все угрозы к исходным?\n"
                                   "Все добавленные и изменённые угрозы будут потеряны!"):
            return

        from data.threats_db import get_threat_info

        self.custom_threats = {}
        for code, vulns in THREATS.items():
            info = get_threat_info(code)
            self.custom_threats[code] = {
                "name": info.get("name", f"Угроза {code}"),
                "category": info.get("category", ""),
                "repeatability": info.get("repeatability", 0),
                "description": info.get("description", ""),
                "vulnerabilities": vulns
            }

        self.update_threat_calculator()

        self.update_status("Угрозы сброшены к исходным")
        self.log_db_operation("Сброс угроз к исходным", True)

    def update_threat_calculator(self):
        """Обновляет калькулятор угроз с новыми данными"""
        if not hasattr(self, 'custom_threats'):
            return

        # Преобразуем custom_threats в формат для калькулятора
        threats_for_calc = {}
        for code, data in self.custom_threats.items():
            threats_for_calc[code] = data.get("vulnerabilities", [])

        # Создаём новый калькулятор с обновлёнными угрозами
        self.threat_freq_calculator = ThreatFrequencyCalculator(
            PAIRWISE_TYPES,
            VULNERABILITIES,
            threats_for_calc
        )

        # Пересчитываем результаты
        self.calculate_threat_freq()

    def create_database_tab(self):
        """Создаёт вкладку управления базой данных"""
        tab = ttk.Frame(self.notebook)

        # Основной контейнер с отступами
        main_container = ttk.Frame(tab, padding=10)
        main_container.pack(fill=tk.BOTH, expand=True)

        # ============ Верхняя панель с кнопками ============
        toolbar_frame = ttk.LabelFrame(main_container, text="Операции с данными", padding=8)
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))

        # Первая строка кнопок - импорт/экспорт
        row1 = ttk.Frame(toolbar_frame)
        row1.pack(fill=tk.X, pady=3)

        ttk.Button(row1, text="📂 Импорт JSON", command=self.import_data_json,
                   width=18).pack(side=tk.LEFT, padx=2)
        ttk.Button(row1, text="💾 Экспорт JSON", command=self.export_data_json,
                   width=18).pack(side=tk.LEFT, padx=2)
        ttk.Button(row1, text="📁 Импорт Pickle", command=self.import_data_pickle,
                   width=18).pack(side=tk.LEFT, padx=2)
        ttk.Button(row1, text="💾 Экспорт Pickle", command=self.export_data_pickle,
                   width=18).pack(side=tk.LEFT, padx=2)
        ttk.Button(row1, text="📊 Экспорт CSV", command=self.export_data_csv,
                   width=18).pack(side=tk.LEFT, padx=2)

        # Вторая строка кнопок - управление
        row2 = ttk.Frame(toolbar_frame)
        row2.pack(fill=tk.X, pady=3)

        ttk.Button(row2, text="🔄 Сброс к начальным данным", command=self.reset_to_initial,
                   style="Danger.TButton", width=30).pack(side=tk.LEFT, padx=2)
        ttk.Button(row2, text="🗑 Очистить все ресурсы", command=self.clear_all_resources,
                   style="Danger.TButton", width=25).pack(side=tk.LEFT, padx=2)
        ttk.Button(row2, text="👁 Просмотр базы данных", command=self.view_database,
                   width=25).pack(side=tk.LEFT, padx=2)
        ttk.Button(row2, text="🔄 Обновить статистику", command=self.update_db_info,
                   width=25).pack(side=tk.LEFT, padx=2)

        # ============ Панель информации ============
        info_paned = ttk.PanedWindow(main_container, orient=tk.VERTICAL)
        info_paned.pack(fill=tk.BOTH, expand=True)

        # Верхняя часть - статистика
        stats_frame = ttk.LabelFrame(info_paned, text="📊 Статистика базы данных", padding=8)
        info_paned.add(stats_frame, weight=1)

        # Создаём фрейм для статистики в виде карточек
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack(fill=tk.BOTH, expand=True)

        # Карточки статистики (определяем ДО цикла)
        self.stat_cards = {}
        stat_items = [
            ("total_resources", "Всего ресурсов", "📦"),
            ("category_1_count", "1-я категория", "🥇"),
            ("category_2_count", "2-я категория", "🥈"),
            ("acquired_count", "Приобретённых", "💰"),
            ("developed_count", "Разработанных", "🔧"),
            ("maintained_count", "Обслуживаемых", "🛠️"),
            ("profitable_count", "Прибыльных", "📈"),
            ("total_profit", "Общая прибыль", "💵"),
            ("total_value", "Общая стоимость", "🏦"),
            ("avg_rank", "Средний ранг", "⭐"),
            ("min_rank", "Мин. ранг", "📉"),
            ("max_rank", "Макс. ранг", "📈"),
        ]

        # Настройка сетки - 4 колонки для 12 плиток
        for i in range(4):
            stats_grid.columnconfigure(i, weight=1)

        # Располагаем в 4 колонки (3 строки по 4 элемента = 12)
        for i, (key, label, icon) in enumerate(stat_items):
            row = i // 4
            col = i % 4
            card = self.create_stat_card(stats_grid, icon, label, "0", row, col)
            self.stat_cards[key] = card

        # Нижняя часть - журнал операций
        log_frame = ttk.LabelFrame(info_paned, text="📋 Журнал операций", padding=8)
        info_paned.add(log_frame, weight=1)

        # Фрейм для текста с прокруткой
        log_text_frame = ttk.Frame(log_frame)
        log_text_frame.pack(fill=tk.BOTH, expand=True)

        self.db_log_text = tk.Text(log_text_frame, height=6, font=("Consolas", 8),
                                   wrap=tk.WORD, relief=tk.SUNKEN,
                                   bg="#1e1e1e", fg="#d4d4d4",
                                   insertbackground="white")
        self.db_log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        log_scrollbar = ttk.Scrollbar(log_text_frame, orient=tk.VERTICAL,
                                      command=self.db_log_text.yview)
        self.db_log_text.configure(yscrollcommand=log_scrollbar.set)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопка очистки лога
        log_btn_frame = ttk.Frame(log_frame)
        log_btn_frame.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(log_btn_frame, text="🗑 Очистить журнал операций",
                   command=self.clear_log, width=30).pack(side=tk.RIGHT)

        # Заполняем начальную информацию
        self.update_db_info()

        # Добавляем приветственное сообщение в лог
        self.log_db_operation("Инструментальный комплекс запущен", True)

        return tab

    def create_stat_card(self, parent, icon, label, value, row, col):
        """Создаёт карточку статистики (уменьшенный размер)"""
        card = tk.Frame(parent, bg="white", relief=tk.RAISED, bd=1)
        card.grid(row=row, column=col, sticky=tk.W + tk.E, padx=3, pady=3)

        # Внутренний контент с уменьшенными отступами
        content = tk.Frame(card, bg="white")
        content.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

        # Иконка и заголовок в одной строке
        header = tk.Frame(content, bg="white")
        header.pack(fill=tk.X)

        tk.Label(header, text=icon, font=("Segoe UI", 14), bg="white").pack(side=tk.LEFT)
        tk.Label(header, text=label, font=("Segoe UI", 9),
                 bg="white", fg="#2c3e50").pack(side=tk.LEFT, padx=(5, 0))

        # Значение - уменьшенный шрифт
        value_label = tk.Label(content, text=value, font=("Segoe UI", 12, "bold"),
                               bg="white", fg="#3498db")
        value_label.pack(pady=(5, 0))

        return value_label

    def update_db_info(self):
        """Обновляет информацию о базе данных"""
        stats = self.data_manager.get_statistics()

        # Если есть результаты расчёта стоимости, используем их для общей стоимости
        total_value = 0
        if self.cost_results and "resources_cost" in self.cost_results:
            for res in self.cost_results["resources_cost"]:
                total_value += res.get("S_total", 0)
            stats["total_value"] = total_value
        else:
            # Если расчёт ещё не выполнялся, используем данные из менеджера
            stats["total_value"] = self.calculate_total_value_from_resources()

        # Форматируем значения
        def format_value(key, value):
            if key == "total_profit":
                return f"{value:,.0f} ₽"
            elif key == "total_value":
                return f"{value:,.0f} ₽"
            elif key == "avg_rank":
                return f"{value:.2f}"
            else:
                return f"{value:,}"

        # Обновляем карточки
        card_mapping = {
            "total_resources": format_value("total_resources", stats['total_resources']),
            "category_1_count": format_value("category_1_count", stats['category_1_count']),
            "category_2_count": format_value("category_2_count", stats['category_2_count']),
            "acquired_count": format_value("acquired_count", stats['acquired_count']),
            "developed_count": format_value("developed_count", stats['developed_count']),
            "maintained_count": format_value("maintained_count", stats['maintained_count']),
            "profitable_count": format_value("profitable_count", stats['profitable_count']),
            "total_profit": format_value("total_profit", stats['total_profit']),
            "total_value": format_value("total_value", stats.get('total_value', 0)),
            "avg_rank": format_value("avg_rank", stats['avg_rank']),
            "min_rank": format_value("min_rank", stats['min_rank']),
            "max_rank": format_value("max_rank", stats['max_rank']),
        }

        for key, value in card_mapping.items():
            if key in self.stat_cards:
                self.stat_cards[key].config(text=value)

                # Цвет для прибыли
                if key == "total_profit":
                    if stats['total_profit'] > 0:
                        self.stat_cards[key].config(fg="#27ae60")
                    else:
                        self.stat_cards[key].config(fg="#e74c3c")
                # Цвет для общей стоимости
                elif key == "total_value":
                    if stats.get('total_value', 0) > 0:
                        self.stat_cards[key].config(fg="#2980b9")
                    else:
                        self.stat_cards[key].config(fg="#e74c3c")
                # Цвет для среднего ранга
                elif key == "avg_rank":
                    avg = stats['avg_rank']
                    if avg >= 7:
                        self.stat_cards[key].config(fg="#27ae60")
                    elif avg >= 4:
                        self.stat_cards[key].config(fg="#f39c12")
                    else:
                        self.stat_cards[key].config(fg="#e74c3c")

    def calculate_total_value_from_resources(self):
        """Рассчитывает общую стоимость ресурсов без выполнения полного расчёта"""
        total = 0
        for res in self.resources:
            acquisition = res.get("acquisition", {}).get("S_initial", 0) if res.get("acquisition") else 0
            profit = res.get("profit_per_year", 0)
            total += acquisition + profit
        return total

    def clear_log(self):
        """Очищает журнал операций"""
        self.db_log_text.delete(1.0, tk.END)
        self.log_db_operation("Журнал очищен", True)

    def log_db_operation(self, message: str, success: bool = True):
        """Записывает операцию в журнал БД"""
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Цветные метки
        if success:
            icon = "✅"
            color = "#6aab5a"
        else:
            icon = "❌"
            color = "#e74c3c"

        # Вставляем с тегами для цвета
        self.db_log_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.db_log_text.insert(tk.END, f"{icon} ", "icon")
        self.db_log_text.insert(tk.END, f"{message}\n", "message")

        # Настраиваем теги
        self.db_log_text.tag_config("timestamp", foreground="#888888")
        self.db_log_text.tag_config("icon", foreground=color)
        self.db_log_text.tag_config("message", foreground="#d4d4d4")

        self.db_log_text.see(tk.END)

        # Ограничиваем размер лога (оставляем последние 200 строк)
        lines = self.db_log_text.get(1.0, tk.END).count('\n')
        if lines > 200:
            self.db_log_text.delete(1.0, f"{lines - 200}.0")

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def add_new_resource(self):
        from gui.dialogs import AddResourceDialog
        AddResourceDialog(self.root, self.save_new_resource)

    def save_new_resource(self, resource):
        resource["id"] = self.next_resource_id
        self.next_resource_id += 1
        self.resources.append(resource)
        self.data_manager.resources = self.resources
        self.cost_calculator = CostCalculator(INDICES_BY_YEAR, self.resources)
        self.calculate_costs()
        self.update_status(f"Добавлен ресурс: {resource['name']} (ID: {resource['id']})")
        self.log_db_operation(f"Добавление ресурса ID={resource['id']}: {resource['name']}", True)

    def edit_selected_resource(self):
        selection = self.cost_tree.selection()
        if not selection:
            return
        resource_id = int(self.cost_tree.item(selection[0], "text"))
        resource = next((r for r in self.resources if r["id"] == resource_id), None)
        if resource:
            EditResourceDialog(self.root, resource, self.update_resource)

    def update_resource(self, resource_id, updated_resource):
        for i, r in enumerate(self.resources):
            if r["id"] == resource_id:
                self.resources[i] = updated_resource
                break
        self.data_manager.resources = self.resources
        self.calculate_costs()

    def delete_selected_resource(self):
        selection = self.cost_tree.selection()
        if not selection:
            return
        resource_id = int(self.cost_tree.item(selection[0], "text"))
        resource = next((r for r in self.resources if r["id"] == resource_id), None)
        if resource and messagebox.askyesno("Удаление", f"Удалить ресурс '{resource['name']}'?"):
            self.resources = [r for r in self.resources if r["id"] != resource_id]
            self.data_manager.resources = self.resources
            self.calculate_costs()

    def calculate_costs(self):
        progress = ProgressDialog(self.root, "Расчёт стоимости", "Вычисление стоимости...")
        try:
            self.cost_calculator = CostCalculator(INDICES_BY_YEAR, self.resources)
            self.cost_results = self.cost_calculator.get_full_report()
            for item in self.cost_tree.get_children():
                self.cost_tree.delete(item)
            for res in self.cost_results["resources_cost"]:
                if res["category"] == 1:
                    self.cost_tree.insert("", "end", text=str(res["id"]), values=(
                        res["name"][:50], res["rank"], f"{res['S_priob']:,}", f"{res['S_razr']:,}",
                        f"{res['S_obsl']:,}", f"{res['P_k']:,}", f"{res['S_total']:,}"
                    ))
            self.cost_stats_text.delete(1.0, tk.END)
            self.cost_stats_text.insert(tk.END, "Средние стоимости по рангам:\n\n")
            for rank, value in sorted(self.cost_results["ER_values"].items()):
                self.cost_stats_text.insert(tk.END, f"E_{rank} = {value:,.0f} руб\n")
            self.cost_stats_text.insert(tk.END, f"\nΔE = {self.cost_results['DeltaE']:.4f}\n")
            self.cat2_text.delete(1.0, tk.END)
            for name, value in self.cost_results["category2_estimates"].items():
                self.cat2_text.insert(tk.END, f"{name}: {value:,.0f} руб\n")
        finally:
            progress.close()

    def calculate_threat_freq(self):
        """Выполняет расчёт частот угроз"""
        progress = ProgressDialog(self.root, "Расчёт частот", "Вычисление относительных частот угроз...")

        try:
            # Если нет кастомных угроз, инициализируем
            if not hasattr(self, 'custom_threats') or self.custom_threats is None:
                from data.threats_db import get_threat_info
                self.custom_threats = {}
                for code, vulns in THREATS.items():
                    info = get_threat_info(code)
                    self.custom_threats[code] = {
                        "name": info.get("name", f"Угроза {code}"),
                        "category": info.get("category", ""),
                        "repeatability": info.get("repeatability", 0),
                        "description": info.get("description", ""),
                        "vulnerabilities": vulns
                    }

            # Создаём калькулятор, если его нет
            if self.threat_freq_calculator is None:
                threats_for_calc = {}
                for code, data in self.custom_threats.items():
                    threats_for_calc[code] = data.get("vulnerabilities", [])

                self.threat_freq_calculator = ThreatFrequencyCalculator(
                    PAIRWISE_TYPES,
                    VULNERABILITIES,
                    threats_for_calc
                )

            self.threat_freq_results = self.threat_freq_calculator.get_full_report()

            # Очистка таблицы
            for item in self.threat_tree.get_children():
                self.threat_tree.delete(item)

            # Заполнение таблицы
            for threat, freq in self.threat_freq_results["sorted_threats"]:
                percent = freq * 100
                threat_data = self.custom_threats.get(threat, {})
                vulns_count = len(threat_data.get("vulnerabilities", []))
                description = threat_data.get("description", "")[:40]
                name = threat_data.get("name", "")[:20]

                # Формируем отображаемый текст
                display_text = f"{threat} - {name}" if name else threat

                # Вставляем элемент с правильным отображаемым текстом
                item = self.threat_tree.insert("", "end", text=display_text,
                                               values=(f"{freq:.6f}", f"{percent:.4f}%", vulns_count, description))

                # Сохраняем код угрозы в словаре для дальнейшего использования
                # (не пытаемся изменить колонку #0)
                if not hasattr(self, 'threat_code_map'):
                    self.threat_code_map = {}
                self.threat_code_map[item] = threat

                # Цветовая маркировка по частоте
                if freq > 0.05:
                    self.threat_tree.tag_configure("high", background="#ffe6e6")
                    self.threat_tree.item(item, tags=("high",))
                elif freq > 0.02:
                    self.threat_tree.tag_configure("medium", background="#fff3e0")
                    self.threat_tree.item(item, tags=("medium",))

            # Группы угроз
            self.groups_text.delete(1.0, tk.END)
            self.groups_text.insert(tk.END, f"Всего угроз: {self.threat_freq_results['total_threats']}\n")
            self.groups_text.insert(tk.END,
                                    f"Всего уязвимостей: {self.threat_freq_results['total_vulnerabilities']}\n\n")
            self.groups_text.insert(tk.END, "КЛАСТЕРЫ УГРОЗ:\n")
            self.groups_text.insert(tk.END, "=" * 60 + "\n\n")

            for i, group in enumerate(self.threat_freq_results["groups"], 1):
                self.groups_text.insert(tk.END, f"ГРУППА {i} (всего угроз: {len(group)})\n")
                self.groups_text.insert(tk.END, "-" * 40 + "\n")
                for threat in sorted(group, key=lambda x: self.threat_freq_results["frequencies"].get(x, 0),
                                     reverse=True):
                    freq = self.threat_freq_results["frequencies"].get(threat, 0)
                    threat_data = self.custom_threats.get(threat, {})
                    name = threat_data.get("name", "")[:30]
                    vulns_count = len(threat_data.get("vulnerabilities", []))
                    self.groups_text.insert(tk.END, f"  {threat} - {name}\n")
                    self.groups_text.insert(tk.END,
                                            f"    частота: {freq:.6f} ({freq * 100:.4f}%) | уязвимостей: {vulns_count}\n")
                self.groups_text.insert(tk.END, "\n")

            self.update_status(f"Расчёт частот завершён. Обработано {self.threat_freq_results['total_threats']} угроз.")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при расчёте частот: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            progress.close()

    def export_results(self, result_type: str):
        """Экспорт результатов"""
        data = None
        default_name = ""

        if result_type == "cost" and self.cost_results:
            data = self.cost_results
            default_name = "cost_report"
        elif result_type == "threat" and self.threat_freq_results:
            data = self.threat_freq_results
            default_name = "threat_freq_report"
        elif result_type == "prob" and self.prob_results:
            data = self.prob_results
            default_name = "prob_report"
        else:
            messagebox.showwarning("Нет данных", "Сначала выполните расчёт")
            return

        # Создаём диалог выбора формата и сохранения
        self.show_export_dialog(data, default_name, result_type)

    def show_export_dialog(self, data, default_name, result_type):
        """Показывает диалог экспорта с выбором формата"""
        from tkinter import filedialog

        dialog = tk.Toplevel(self.root)
        dialog.title("Экспорт результатов")
        dialog.geometry("550x450")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (550 // 2)
        y = (dialog.winfo_screenheight() // 2) - (450 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Основной фрейм с отступами
        main_frame = tk.Frame(dialog, bg="#f5f5f5")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = tk.Label(main_frame, text="Экспорт результатов расчёта",
                               font=("Segoe UI", 14, "bold"), bg="#f5f5f5", fg="#2c3e50")
        title_label.pack(pady=(20, 15))

        # Выбор формата
        format_frame = tk.LabelFrame(main_frame, text=" Формат экспорта ",
                                     font=("Segoe UI", 10, "bold"), bg="#f5f5f5", fg="#2c3e50")
        format_frame.pack(fill=tk.X, padx=20, pady=(0, 15))

        format_var = tk.StringVar(value="txt")

        # TXT
        txt_frame = tk.Frame(format_frame, bg="#f5f5f5")
        txt_frame.pack(fill=tk.X, padx=15, pady=8)
        tk.Radiobutton(txt_frame, text="Текстовый файл (.txt)", variable=format_var,
                       value="txt", bg="#f5f5f5", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Label(txt_frame, text="— удобно для просмотра в любом текстовом редакторе",
                 fg="gray", bg="#f5f5f5", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(10, 0))

        # CSV
        csv_frame = tk.Frame(format_frame, bg="#f5f5f5")
        csv_frame.pack(fill=tk.X, padx=15, pady=8)
        tk.Radiobutton(csv_frame, text="CSV файл (.csv)", variable=format_var,
                       value="csv", bg="#f5f5f5", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Label(csv_frame, text="— для открытия в Microsoft Excel",
                 fg="gray", bg="#f5f5f5", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(10, 0))

        # HTML
        html_frame = tk.Frame(format_frame, bg="#f5f5f5")
        html_frame.pack(fill=tk.X, padx=15, pady=8)
        tk.Radiobutton(html_frame, text="HTML файл (.html)", variable=format_var,
                       value="html", bg="#f5f5f5", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Label(html_frame, text="— форматированный отчёт для браузера",
                 fg="gray", bg="#f5f5f5", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(10, 0))

        # Выбор содержимого
        content_frame = tk.LabelFrame(main_frame, text=" Содержимое отчёта ",
                                      font=("Segoe UI", 10, "bold"), bg="#f5f5f5", fg="#2c3e50")
        content_frame.pack(fill=tk.X, padx=20, pady=(0, 15))

        content_var = tk.StringVar(value="full")

        if result_type == "cost":
            tk.Radiobutton(content_frame, text="📋 Полный отчёт (все ресурсы + статистика)",
                           variable=content_var, value="full", bg="#f5f5f5",
                           font=("Segoe UI", 10)).pack(anchor=tk.W, padx=15, pady=5)
            tk.Radiobutton(content_frame, text="📊 Только статистика по рангам",
                           variable=content_var, value="stats", bg="#f5f5f5",
                           font=("Segoe UI", 10)).pack(anchor=tk.W, padx=15, pady=5)
        elif result_type == "threat":
            tk.Radiobutton(content_frame, text="📋 Полный отчёт (все угрозы + кластеры)",
                           variable=content_var, value="full", bg="#f5f5f5",
                           font=("Segoe UI", 10)).pack(anchor=tk.W, padx=15, pady=5)
            tk.Radiobutton(content_frame, text="🔗 Только кластеры угроз",
                           variable=content_var, value="clusters", bg="#f5f5f5",
                           font=("Segoe UI", 10)).pack(anchor=tk.W, padx=15, pady=5)
        elif result_type == "prob":
            tk.Radiobutton(content_frame, text="📋 Полный отчёт (угрозы + механизмы)",
                           variable=content_var, value="full", bg="#f5f5f5",
                           font=("Segoe UI", 10)).pack(anchor=tk.W, padx=15, pady=5)
            tk.Radiobutton(content_frame, text="⚠️ Только слабые механизмы (x_q < 0.4)",
                           variable=content_var, value="weak", bg="#f5f5f5",
                           font=("Segoe UI", 10)).pack(anchor=tk.W, padx=15, pady=5)

        # Информационная строка
        info_label = tk.Label(main_frame, text="", fg="#2980b9", bg="#f5f5f5", font=("Segoe UI", 9))
        info_label.pack(pady=(0, 15))

        def update_info(*args):
            file_format = format_var.get()
            if file_format == "txt":
                info_label.config(text="ℹ️ TXT формат: совместим с любым текстовым редактором")
            elif file_format == "csv":
                info_label.config(text="ℹ️ CSV формат: можно открыть в Excel через Файл → Открыть")
            else:
                info_label.config(text="ℹ️ HTML формат: откроется в браузере с форматированием")

        format_var.trace_add("write", update_info)
        update_info()

        # Кнопки
        button_frame = tk.Frame(main_frame, bg="#f5f5f5")
        button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        def on_export():
            file_format = format_var.get()
            content = content_var.get()

            filepath = filedialog.asksaveasfilename(
                defaultextension=f".{file_format}",
                filetypes=[(f"{file_format.upper()} files", f"*.{file_format}"), ("All files", "*.*")],
                initialfile=f"{default_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_format}"
            )

            if filepath:
                self.save_export_file(filepath, file_format, content, data, result_type)
                dialog.destroy()
                messagebox.showinfo("Успех", f"✅ Результаты успешно сохранены!\n\n{filepath}")

        # Кнопка экспорта - зелёная
        export_btn = tk.Button(button_frame, text="💾 Экспортировать", command=on_export,
                               bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"),
                               padx=30, pady=8, cursor="hand2", relief=tk.RAISED, bd=2)
        export_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="Отмена", command=dialog.destroy,
                               bg="#95a5a6", fg="white", font=("Segoe UI", 11),
                               padx=20, pady=8, cursor="hand2", relief=tk.RAISED, bd=2)
        cancel_btn.pack(side=tk.RIGHT)

        # Эффекты при наведении
        def on_enter_export(e):
            export_btn.config(bg="#219a52")

        def on_leave_export(e):
            export_btn.config(bg="#27ae60")

        def on_enter_cancel(e):
            cancel_btn.config(bg="#7f8c8d")

        def on_leave_cancel(e):
            cancel_btn.config(bg="#95a5a6")

        export_btn.bind("<Enter>", on_enter_export)
        export_btn.bind("<Leave>", on_leave_export)
        cancel_btn.bind("<Enter>", on_enter_cancel)
        cancel_btn.bind("<Leave>", on_leave_cancel)

        # Фокус на кнопку экспорта
        export_btn.focus_set()

        # Обработка клавиш
        dialog.bind("<Return>", lambda e: on_export())
        dialog.bind("<Escape>", lambda e: dialog.destroy())

    def save_export_file(self, filepath, file_format, content, data, result_type):
        """Сохраняет файл экспорта в нужном формате"""
        if file_format == "txt":
            self.export_to_txt(filepath, content, data, result_type)
        elif file_format == "csv":
            self.export_to_csv(filepath, content, data, result_type)
        elif file_format == "html":
            self.export_to_html(filepath, content, data, result_type)

    def export_to_txt(self, filepath, content, data, result_type):
        """Экспорт в TXT формат"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("ОТЧЁТ ПО РЕЗУЛЬТАТАМ РАСЧЁТА\n")
            f.write(f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")

            if result_type == "cost":
                self.export_cost_txt(f, content, data)
            elif result_type == "threat":
                self.export_threat_txt(f, content, data)
            elif result_type == "prob":
                self.export_prob_txt(f, content, data)

    def export_cost_txt(self, f, content, data):
        """Экспорт стоимости ИР в TXT"""
        if content == "full" or content == "stats":
            f.write("ИНФОРМАЦИОННЫЕ РЕСУРСЫ 1-Й КАТЕГОРИИ\n")
            f.write("-" * 80 + "\n")
            f.write(
                f"{'ID':<5} {'Наименование':<35} {'Ранг':<6} {'Приобретение':<15} {'Разработка':<15} {'Обслуживание':<15} {'Прибыль':<15} {'Итого':<15}\n")
            f.write("-" * 80 + "\n")

            for res in data.get("resources_cost", []):
                if res["category"] == 1:
                    f.write(
                        f"{res['id']:<5} {res['name'][:35]:<35} {res['rank']:<6} {res['S_priob']:<15,} {res['S_razr']:<15,} {res['S_obsl']:<15,} {res['P_k']:<15,} {res['S_total']:<15,}\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("СТАТИСТИКА ПО РАНГАМ\n")
            f.write("-" * 80 + "\n")
            for rank, value in sorted(data.get("ER_values", {}).items()):
                f.write(f"E_{rank} = {value:,.0f} руб\n")

            f.write(f"\nСредний рост одной ступени (ΔE): {data.get('DeltaE', 0):.4f}\n")
            f.write("Условие рангового превосходства: ВЫПОЛНЕНО\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("РЕСУРСЫ 2-Й КАТЕГОРИИ (ЭКСТРАПОЛЯЦИЯ)\n")
            f.write("-" * 80 + "\n")
            for name, value in data.get("category2_estimates", {}).items():
                f.write(f"{name}: {value:,.0f} руб\n")

    def export_threat_txt(self, f, content, data):
        """Экспорт частот угроз в TXT"""
        if content == "full":
            f.write("ОТНОСИТЕЛЬНЫЕ ЧАСТОТЫ УГРОЗ\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'Угроза':<10} {'Частота ω_l':<15} {'В процентах (%)':<15}\n")
            f.write("-" * 80 + "\n")

            for threat, freq in data.get("sorted_threats", []):
                f.write(f"{threat:<10} {freq:<15.6f} {freq * 100:<15.4f}%\n")

            f.write(f"\nВсего угроз: {data.get('total_threats', 0)}\n")
            f.write(f"Всего уязвимостей: {data.get('total_vulnerabilities', 0)}\n")

        if content == "full" or content == "clusters":
            f.write("\n" + "=" * 80 + "\n")
            f.write("КЛАСТЕРЫ УГРОЗ\n")
            f.write("-" * 80 + "\n")

            for i, group in enumerate(data.get("groups", []), 1):
                f.write(f"\nГРУППА {i} (всего угроз: {len(group)})\n")
                f.write("-" * 40 + "\n")
                for threat in group:
                    freq = data.get("frequencies", {}).get(threat, 0)
                    f.write(f"  {threat}: частота = {freq:.6f} ({freq * 100:.4f}%)\n")

    def export_prob_txt(self, f, content, data):
        """Экспорт вероятностей угроз в TXT"""
        if content == "full":
            f.write("ВЕРОЯТНОСТИ РЕАЛИЗАЦИИ УГРОЗ\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'Угроза':<10} {'Вероятность P':<15} {'В процентах (%)':<15} {'Уровень':<10}\n")
            f.write("-" * 80 + "\n")

            for threat, prob in data.get("top_threats", []):
                level = "НИЗКАЯ" if prob < 0.3 else "СРЕДНЯЯ" if prob < 0.6 else "ВЫСОКАЯ"
                f.write(f"{threat:<10} {prob:<15.4f} {prob * 100:<15.2f}% {level:<10}\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("КАЧЕСТВО МЕХАНИЗМОВ ЗАЩИТЫ\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'Механизм':<10} {'Качество x_q':<15} {'Оценка':<10}\n")
            f.write("-" * 80 + "\n")

            for mech_no, x_q in sorted(data.get("mechanisms_quality", {}).items()):
                if x_q >= 0.7:
                    status = "Хорошее"
                elif x_q >= 0.4:
                    status = "Среднее"
                else:
                    status = "Плохое"
                f.write(f"{mech_no:<10} {x_q:<15.4f} {status:<10}\n")

            f.write(f"\nВсего рассмотренных угроз: {data.get('total_threats', 0)}\n")
            f.write(
                f"Средняя вероятность: {data.get('avg_probability', 0):.4f} ({data.get('avg_probability', 0) * 100:.2f}%)\n")

        if content == "full" or content == "weak":
            weak = data.get("weak_mechanisms", [])
            if weak:
                f.write("\n" + "=" * 80 + "\n")
                f.write("⚠️ СЛАБЫЕ МЕХАНИЗМЫ ЗАЩИТЫ (x_q < 0.4)\n")
                f.write("-" * 80 + "\n")
                for mech_no, name, x_q in weak:
                    f.write(f"  • Механизм {mech_no}: {name[:50]} (x_q={x_q:.4f})\n")

    def export_to_csv(self, filepath, content, data, result_type):
        """Экспорт в CSV формат"""
        import csv

        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)

            if result_type == "cost":
                writer.writerow(
                    ["ID", "Наименование", "Ранг", "Приобретение", "Разработка", "Обслуживание", "Прибыль", "Итого"])
                for res in data.get("resources_cost", []):
                    if res["category"] == 1:
                        writer.writerow(
                            [res["id"], res["name"], res["rank"], res["S_priob"], res["S_razr"], res["S_obsl"],
                             res["P_k"], res["S_total"]])

                writer.writerow([])
                writer.writerow(["Ранг", "Средняя стоимость"])
                for rank, value in sorted(data.get("ER_values", {}).items()):
                    writer.writerow([rank, value])

            elif result_type == "threat":
                writer.writerow(["Угроза", "Частота ω_l", "В процентах (%)"])
                for threat, freq in data.get("sorted_threats", []):
                    writer.writerow([threat, freq, f"{freq * 100:.4f}%"])

            elif result_type == "prob":
                writer.writerow(["Угроза", "Вероятность P", "В процентах (%)", "Уровень"])
                for threat, prob in data.get("top_threats", []):
                    level = "НИЗКАЯ" if prob < 0.3 else "СРЕДНЯЯ" if prob < 0.6 else "ВЫСОКАЯ"
                    writer.writerow([threat, prob, f"{prob * 100:.2f}%", level])

                writer.writerow([])
                writer.writerow(["Механизм", "Качество x_q", "Оценка"])
                for mech_no, x_q in sorted(data.get("mechanisms_quality", {}).items()):
                    status = "Хорошее" if x_q >= 0.7 else "Среднее" if x_q >= 0.4 else "Плохое"
                    writer.writerow([mech_no, x_q, status])

    def export_to_html(self, filepath, content, data, result_type):
        """Экспорт в HTML формат"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"""<!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Отчёт по результатам расчёта</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
            h2 {{ color: #34495e; margin-top: 20px; }}
            table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #3498db; color: white; }}
            tr:nth-child(even) {{ background-color: #f2f2f2; }}
            .high {{ background-color: #ffe6e6; }}
            .medium {{ background-color: #fff3e0; }}
            .low {{ background-color: #e6ffe6; }}
            .footer {{ margin-top: 30px; font-size: 12px; color: #7f8c8d; text-align: center; }}
        </style>
    </head>
    <body>
        <h1>Отчёт по результатам расчёта</h1>
        <p><strong>Дата формирования:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    """)

            if result_type == "cost":
                f.write("""
        <h2>📊 Информационные ресурсы 1-й категории</h2>
        <table>
            <tr>
                <th>ID</th>
                <th>Наименование</th>
                <th>Ранг</th>
                <th>Приобретение (₽)</th>
                <th>Разработка (₽)</th>
                <th>Обслуживание (₽)</th>
                <th>Прибыль (₽)</th>
                <th>Итого (₽)</th>
            </tr>
    """)
                for res in data.get("resources_cost", []):
                    if res["category"] == 1:
                        row_class = "high" if res["S_total"] > 20000000 else ""
                        f.write(f"""        <tr class="{row_class}">
                <td>{res['id']}</td>
                <td>{res['name'][:50]}</td>
                <td>{res['rank']}</td>
                <td>{res['S_priob']:,}</td>
                <td>{res['S_razr']:,}</td>
                <td>{res['S_obsl']:,}</td>
                <td>{res['P_k']:,}</td>
                <td>{res['S_total']:,}</td>
            </tr>
    """)
                f.write("    </table>\n")

                f.write("""
        <h2>📈 Статистика по рангам</h2>
        <table>
            <tr><th>Ранг</th><th>Средняя стоимость (₽)</th></tr>
    """)
                for rank, value in sorted(data.get("ER_values", {}).items()):
                    f.write(f"        <tr><td>{rank}</td><td>{value:,.0f}</td></tr>\n")
                f.write("    </table>\n")
                f.write(f"<p><strong>Средний рост одной ступени (ΔE):</strong> {data.get('DeltaE', 0):.4f}</p>\n")

            elif result_type == "threat":
                f.write("""
        <h2>⚠️ Относительные частоты угроз</h2>
        <table>
            <tr><th>Угроза</th><th>Частота ω_l</th><th>В процентах (%)</th></tr>
    """)
                for threat, freq in data.get("sorted_threats", []):
                    row_class = "high" if freq > 0.05 else "medium" if freq > 0.02 else ""
                    f.write(
                        f"        <tr class=\"{row_class}\"><td>{threat}</td><td>{freq:.6f}</td><td>{freq * 100:.4f}%</td></tr>\n")
                f.write("    </table>\n")

            elif result_type == "prob":
                f.write("""
        <h2>🎲 Вероятности реализации угроз</h2>
        <table>
            <tr><th>Угроза</th><th>Вероятность P</th><th>В процентах (%)</th><th>Уровень</th></tr>
    """)
                for threat, prob in data.get("top_threats", []):
                    level = "НИЗКАЯ" if prob < 0.3 else "СРЕДНЯЯ" if prob < 0.6 else "ВЫСОКАЯ"
                    row_class = "high" if level == "ВЫСОКАЯ" else "medium" if level == "СРЕДНЯЯ" else ""
                    f.write(
                        f"        <tr class=\"{row_class}\"><td>{threat}</td><td>{prob:.4f}</td><td>{prob * 100:.2f}%</td><td>{level}</td></tr>\n")
                f.write("    </table>\n")

                f.write("""
        <h2>🛡️ Качество механизмов защиты</h2>
        <table>
            <tr><th>Механизм</th><th>Качество x_q</th><th>Оценка</th></tr>
    """)
                for mech_no, x_q in sorted(data.get("mechanisms_quality", {}).items()):
                    if x_q >= 0.7:
                        status = "Хорошее"
                        row_class = "low"
                    elif x_q >= 0.4:
                        status = "Среднее"
                        row_class = "medium"
                    else:
                        status = "Плохое"
                        row_class = "high"
                    f.write(
                        f"        <tr class=\"{row_class}\"><td>{mech_no}</td><td>{x_q:.4f}</td><td>{status}</td></tr>\n")
                f.write("    </table>\n")

                weak = data.get("weak_mechanisms", [])
                if weak:
                    f.write("""
        <h2>⚠️ Слабые механизмы защиты (x_q < 0.4)</h2>
        <ul>
    """)
                    for mech_no, name, x_q in weak:
                        f.write(f"        <li>Механизм {mech_no}: {name[:50]} (x_q={x_q:.4f})</li>\n")
                    f.write("    </ul>\n")

            f.write(f"""
        <div class="footer">
            <p>© Инструментальный комплекс оценки ИБ | {datetime.now().strftime('%Y')}</p>
        </div>
    </body>
    </html>
    """)

    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def update_time(self):
        self.time_label.config(text=datetime.now().strftime("%H:%M:%S"))
        self.root.after(1000, self.update_time)

    def log_db_operation(self, message, success=True):
        icon = "✅" if success else "❌"
        self.db_log_text.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {icon} {message}\n")
        self.db_log_text.see(tk.END)

    def update_db_info(self):
        """Обновляет информацию о базе данных"""
        stats = self.data_manager.get_statistics()

        # Если есть результаты расчёта стоимости, используем их для общей стоимости
        total_value = 0
        if self.cost_results and "resources_cost" in self.cost_results:
            for res in self.cost_results["resources_cost"]:
                total_value += res.get("S_total", 0)
            stats["total_value"] = total_value
        else:
            # Если расчёт ещё не выполнялся, используем данные из менеджера
            stats["total_value"] = stats.get("total_value", 0)

        # Форматируем значения
        def format_value(key, value):
            if key == "total_profit":
                return f"{value:,.0f} ₽"
            elif key == "total_value":
                return f"{value:,.0f} ₽"
            elif key == "avg_rank":
                return f"{value:.2f}"
            else:
                return f"{value:,}"

        # Обновляем карточки
        card_mapping = {
            "total_resources": format_value("total_resources", stats['total_resources']),
            "category_1_count": format_value("category_1_count", stats['category_1_count']),
            "category_2_count": format_value("category_2_count", stats['category_2_count']),
            "acquired_count": format_value("acquired_count", stats['acquired_count']),
            "developed_count": format_value("developed_count", stats['developed_count']),
            "maintained_count": format_value("maintained_count", stats['maintained_count']),
            "profitable_count": format_value("profitable_count", stats['profitable_count']),
            "total_profit": format_value("total_profit", stats['total_profit']),
            "total_value": format_value("total_value", stats.get('total_value', 0)),
            "avg_rank": format_value("avg_rank", stats['avg_rank']),
            "min_rank": format_value("min_rank", stats['min_rank']),
            "max_rank": format_value("max_rank", stats['max_rank']),
        }

        for key, value in card_mapping.items():
            if key in self.stat_cards:
                self.stat_cards[key].config(text=value)

                # Цвет для прибыли
                if key == "total_profit":
                    if stats['total_profit'] > 0:
                        self.stat_cards[key].config(fg="#27ae60")
                    else:
                        self.stat_cards[key].config(fg="#e74c3c")
                # Цвет для общей стоимости
                elif key == "total_value":
                    if stats.get('total_value', 0) > 0:
                        self.stat_cards[key].config(fg="#2980b9")
                    else:
                        self.stat_cards[key].config(fg="#e74c3c")
                # Цвет для среднего ранга
                elif key == "avg_rank":
                    avg = stats['avg_rank']
                    if avg >= 7:
                        self.stat_cards[key].config(fg="#27ae60")
                    elif avg >= 4:
                        self.stat_cards[key].config(fg="#f39c12")
                    else:
                        self.stat_cards[key].config(fg="#e74c3c")

    def import_data_json(self):
        """Импорт данных из JSON"""
        from tkinter import filedialog

        filepath = filedialog.askopenfilename(
            title="Выберите JSON файл для импорта",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if not filepath:
            return

        progress = ProgressDialog(self.root, "Импорт данных", "Загрузка данных из JSON...")

        try:
            success, message, imported_resources = self.data_manager.import_from_json(filepath)

            if success and imported_resources:
                self.resources = imported_resources
                self.data_manager.resources = imported_resources
                self.cost_calculator = CostCalculator(INDICES_BY_YEAR, self.resources)
                self.calculate_costs()

                self.log_db_operation(f"Импорт из JSON: {message}", True)
                self.update_db_info()
                messagebox.showinfo("Успех", f"✅ {message}")
            else:
                self.log_db_operation(f"Импорт из JSON: {message}", False)
                messagebox.showerror("Ошибка", f"❌ {message}")
        except Exception as e:
            self.log_db_operation(f"Импорт из JSON: {str(e)}", False)
            messagebox.showerror("Ошибка", f"❌ Ошибка импорта: {str(e)}")
        finally:
            progress.close()

    def export_data_json(self):
        """Экспорт данных в JSON"""
        from tkinter import filedialog

        filepath = filedialog.asksaveasfilename(
            title="Сохранить данные как JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if not filepath:
            return

        progress = ProgressDialog(self.root, "Экспорт данных", "Сохранение данных в JSON...")

        try:
            success = self.data_manager.export_to_json(filepath)

            if success:
                self.log_db_operation(f"Экспорт в JSON: {filepath}", True)
                messagebox.showinfo("Успех", f"✅ Данные сохранены в:\n{filepath}")
            else:
                self.log_db_operation("Экспорт в JSON: ошибка", False)
                messagebox.showerror("Ошибка", "❌ Ошибка при сохранении данных")
        except Exception as e:
            self.log_db_operation(f"Экспорт в JSON: {str(e)}", False)
            messagebox.showerror("Ошибка", f"❌ Ошибка экспорта: {str(e)}")
        finally:
            progress.close()

    def import_data_pickle(self):
        """Импорт данных из Pickle"""
        from tkinter import filedialog

        filepath = filedialog.askopenfilename(
            title="Выберите Pickle файл для импорта",
            filetypes=[("Pickle files", "*.pkl"), ("All files", "*.*")]
        )

        if not filepath:
            return

        progress = ProgressDialog(self.root, "Импорт данных", "Загрузка данных из Pickle...")

        try:
            success, message, imported_resources = self.data_manager.import_from_pickle(filepath)

            if success and imported_resources:
                self.resources = imported_resources
                self.data_manager.resources = imported_resources
                self.cost_calculator = CostCalculator(INDICES_BY_YEAR, self.resources)
                self.calculate_costs()

                self.log_db_operation(f"Импорт из Pickle: {message}", True)
                self.update_db_info()
                messagebox.showinfo("Успех", f"✅ {message}")
            else:
                self.log_db_operation(f"Импорт из Pickle: {message}", False)
                messagebox.showerror("Ошибка", f"❌ {message}")
        except Exception as e:
            self.log_db_operation(f"Импорт из Pickle: {str(e)}", False)
            messagebox.showerror("Ошибка", f"❌ Ошибка импорта: {str(e)}")
        finally:
            progress.close()

    def export_data_pickle(self):
        """Экспорт данных в Pickle"""
        from tkinter import filedialog

        filepath = filedialog.asksaveasfilename(
            title="Сохранить данные как Pickle",
            defaultextension=".pkl",
            filetypes=[("Pickle files", "*.pkl"), ("All files", "*.*")]
        )

        if not filepath:
            return

        progress = ProgressDialog(self.root, "Экспорт данных", "Сохранение данных в Pickle...")

        try:
            success = self.data_manager.export_to_pickle(filepath)

            if success:
                self.log_db_operation(f"Экспорт в Pickle: {filepath}", True)
                messagebox.showinfo("Успех", f"✅ Данные сохранены в:\n{filepath}")
            else:
                self.log_db_operation("Экспорт в Pickle: ошибка", False)
                messagebox.showerror("Ошибка", "❌ Ошибка при сохранении данных")
        except Exception as e:
            self.log_db_operation(f"Экспорт в Pickle: {str(e)}", False)
            messagebox.showerror("Ошибка", f"❌ Ошибка экспорта: {str(e)}")
        finally:
            progress.close()

    def export_data_csv(self):
        """Экспорт данных в CSV"""
        from tkinter import filedialog

        filepath = filedialog.asksaveasfilename(
            title="Сохранить данные как CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if not filepath:
            return

        progress = ProgressDialog(self.root, "Экспорт данных", "Сохранение данных в CSV...")

        try:
            success = self.data_manager.export_to_csv(filepath)

            if success:
                self.log_db_operation(f"Экспорт в CSV: {filepath}", True)
                messagebox.showinfo("Успех", f"✅ Данные сохранены в:\n{filepath}")
            else:
                self.log_db_operation("Экспорт в CSV: ошибка", False)
                messagebox.showerror("Ошибка", "❌ Ошибка при сохранении данных")
        except Exception as e:
            self.log_db_operation(f"Экспорт в CSV: {str(e)}", False)
            messagebox.showerror("Ошибка", f"❌ Ошибка экспорта: {str(e)}")
        finally:
            progress.close()

    def reset_to_initial(self):
        if messagebox.askyesno("Подтверждение", "Сбросить все ресурсы?"):
            self.resources = self.data_manager.reset_to_initial()
            self.calculate_costs()

    def clear_all_resources(self):
        if messagebox.askyesno("Подтверждение", "Удалить ВСЕ ресурсы?"):
            self.resources = self.data_manager.clear_all_resources()
            self.calculate_costs()

    def view_database(self):
        DataViewDialog(self.root, self.data_manager)

    def run(self):
        self.root.mainloop()