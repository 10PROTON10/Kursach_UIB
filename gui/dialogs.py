"""
Диалоговые окна для взаимодействия с пользователем
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime


class ProgressDialog:
    """Диалог прогресса выполнения операций"""

    def __init__(self, parent, title="Выполнение операции", text="Идёт расчёт..."):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x120")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Центрируем окно
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (120 // 2)
        self.dialog.geometry(f"+{x}+{y}")

        # Метка с текстом
        self.label = tk.Label(self.dialog, text=text, font=("Segoe UI", 10))
        self.label.pack(pady=(20, 10))

        # Прогресс-бар
        self.progress = ttk.Progressbar(self.dialog, mode='indeterminate', length=300)
        self.progress.pack(pady=5)
        self.progress.start(10)

    def close(self):
        """Закрывает диалог"""
        self.progress.stop()
        self.dialog.destroy()


class ExportDialog:
    """Диалог экспорта результатов"""

    def __init__(self, parent, data: dict, default_filename: str = "report"):
        self.parent = parent
        self.data = data
        self.default_filename = default_filename
        self.result = None
        self.show()

    def show(self):
        """Показывает диалог выбора формата и места сохранения"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Экспорт результатов")
        dialog.geometry("450x200")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()

        # Центрируем
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (450 // 2)
        y = (dialog.winfo_screenheight() // 2) - (200 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Выбор формата
        format_frame = ttk.LabelFrame(dialog, text="Формат экспорта", padding=10)
        format_frame.pack(fill=tk.X, padx=20, pady=10)

        format_var = tk.StringVar(value="txt")
        ttk.Radiobutton(format_frame, text="Текстовый файл (.txt)",
                       variable=format_var, value="txt").pack(anchor=tk.W)
        ttk.Radiobutton(format_frame, text="CSV файл (.csv)",
                       variable=format_var, value="csv").pack(anchor=tk.W, pady=(5, 0))
        ttk.Radiobutton(format_frame, text="HTML файл (.html)",
                       variable=format_var, value="html").pack(anchor=tk.W, pady=(5, 0))

        # Имя файла
        name_frame = ttk.Frame(dialog)
        name_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(name_frame, text="Имя файла:").pack(side=tk.LEFT)

        filename_var = tk.StringVar(value=f"{self.default_filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        filename_entry = ttk.Entry(name_frame, textvariable=filename_var, width=30)
        filename_entry.pack(side=tk.LEFT, padx=(10, 0))

        # Кнопки
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        def on_export():
            file_format = format_var.get()
            filename = filename_var.get()

            if not filename:
                messagebox.showerror("Ошибка", "Введите имя файла")
                return

            filetypes = {
                "txt": [("Text files", "*.txt")],
                "csv": [("CSV files", "*.csv")],
                "html": [("HTML files", "*.html")]
            }

            filepath = filedialog.asksaveasfilename(
                defaultextension=f".{file_format}",
                filetypes=filetypes.get(file_format, [("All files", "*.*")]),
                initialfile=f"{filename}.{file_format}"
            )

            if filepath:
                self.result = {"format": file_format, "filepath": filepath}
                dialog.destroy()

        ttk.Button(button_frame, text="Экспорт", command=on_export).pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)


class InputDialog:
    """Диалог для ввода экспертных оценок"""

    def __init__(self, parent, title: str, fields: list):
        """
        Args:
            parent: Родительское окно
            title: Заголовок диалога
            fields: Список полей [{"name": "имя", "type": "str/int/float", "default": значение}]
        """
        self.parent = parent
        self.title = title
        self.fields = fields
        self.result = None
        self.show()

    def show(self):
        """Показывает диалог ввода"""
        dialog = tk.Toplevel(self.parent)
        dialog.title(self.title)
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()

        # Центрируем
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Основной фрейм с прокруткой
        canvas = tk.Canvas(dialog)
        scrollbar = ttk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Поля ввода
        self.entries = {}

        for i, field in enumerate(self.fields):
            frame = ttk.Frame(scrollable_frame)
            frame.pack(fill=tk.X, padx=20, pady=10)

            ttk.Label(frame, text=field["name"], width=25, anchor=tk.W).pack(side=tk.LEFT)

            if field.get("type") == "choice":
                var = tk.StringVar(value=field.get("default", ""))
                combo = ttk.Combobox(frame, textvariable=var, values=field.get("choices", []),
                                     width=30, state="readonly")
                combo.pack(side=tk.LEFT, padx=(10, 0))
                self.entries[field["name"]] = var
            else:
                var = tk.StringVar(value=str(field.get("default", "")))
                entry = ttk.Entry(frame, textvariable=var, width=32)
                entry.pack(side=tk.LEFT, padx=(10, 0))
                self.entries[field["name"]] = var

        # Кнопки
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        def on_submit():
            self.result = {}
            for field in self.fields:
                name = field["name"]
                value = self.entries[name].get()

                if field.get("type") == "int":
                    try:
                        value = int(value)
                    except ValueError:
                        messagebox.showerror("Ошибка", f"Поле '{name}' должно быть целым числом")
                        return
                elif field.get("type") == "float":
                    try:
                        value = float(value)
                    except ValueError:
                        messagebox.showerror("Ошибка", f"Поле '{name}' должно быть числом")
                        return

                self.result[name] = value

            dialog.destroy()

        ttk.Button(button_frame, text="Сохранить", command=on_submit, style="Accent.TButton").pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        # Ожидание
        dialog.wait_window()


class AddResourceDialog:
    """Диалог добавления нового информационного ресурса"""

    def __init__(self, parent, on_save_callback):
        self.parent = parent
        self.on_save_callback = on_save_callback
        self.result = None
        self.show()

    def show(self):
        """Показывает диалог добавления ресурса"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Добавление информационного ресурса")
        dialog.geometry("900x700")
        dialog.transient(self.parent)
        dialog.grab_set()

        # Центрируем
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (900 // 2)
        y = (dialog.winfo_screenheight() // 2) - (700 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Создаём вкладки
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка 1: Основные параметры
        main_tab = ttk.Frame(notebook)
        notebook.add(main_tab, text="Основные параметры")

        # Вкладка 2: Приобретение
        acquire_tab = ttk.Frame(notebook)
        notebook.add(acquire_tab, text="Приобретение")

        # Вкладка 3: Разработка
        develop_tab = ttk.Frame(notebook)
        notebook.add(develop_tab, text="Разработка")

        # Вкладка 4: Обслуживание
        maintain_tab = ttk.Frame(notebook)
        notebook.add(maintain_tab, text="Обслуживание")

        # Вкладка 5: Доходность
        profit_tab = ttk.Frame(notebook)
        notebook.add(profit_tab, text="Доходность")

        # Словарь для хранения переменных
        self.vars = {}

        # ============ Вкладка 1: Основные параметры ============
        main_frame = ttk.LabelFrame(main_tab, text="Общая информация", padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(main_frame, text="Название ресурса:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vars["name"] = tk.StringVar(value="Новый информационный ресурс")
        ttk.Entry(main_frame, textvariable=self.vars["name"], width=50).grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        ttk.Label(main_frame, text="Ранг (1-10):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.vars["rank"] = tk.IntVar(value=5)
        ttk.Spinbox(main_frame, from_=1, to=10, textvariable=self.vars["rank"], width=10).grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        ttk.Label(main_frame, text="Категория:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.vars["category"] = tk.IntVar(value=1)
        ttk.Radiobutton(main_frame, text="1-я категория", variable=self.vars["category"], value=1).grid(row=2, column=1, sticky=tk.W, padx=(10, 0))
        ttk.Radiobutton(main_frame, text="2-я категория", variable=self.vars["category"], value=2).grid(row=2, column=2, sticky=tk.W, padx=(10, 0))

        ttk.Label(main_frame, text="Первый год эксплуатации:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.vars["first_expl_year"] = tk.IntVar(value=2023)
        ttk.Spinbox(main_frame, from_=2018, to=2030, textvariable=self.vars["first_expl_year"], width=10).grid(row=3, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        ttk.Label(main_frame, text="Текущий год эксплуатации:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.vars["current_expl_year"] = tk.IntVar(value=2024)
        ttk.Spinbox(main_frame, from_=2018, to=2030, textvariable=self.vars["current_expl_year"], width=10).grid(row=4, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        ttk.Label(main_frame, text="Плановый срок (лет):").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.vars["T_plan"] = tk.IntVar(value=5)
        ttk.Spinbox(main_frame, from_=1, to=20, textvariable=self.vars["T_plan"], width=10).grid(row=5, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # ============ Вкладка 2: Приобретение ============
        acquire_frame = ttk.LabelFrame(acquire_tab, text="Параметры приобретения", padding=15)
        acquire_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.vars["has_acquisition"] = tk.BooleanVar(value=False)
        ttk.Checkbutton(acquire_frame, text="Ресурс был приобретён", variable=self.vars["has_acquisition"]).pack(anchor=tk.W, pady=5)

        self.acquire_subframe = ttk.Frame(acquire_frame)
        self.acquire_subframe.pack(fill=tk.X, pady=10)

        ttk.Label(self.acquire_subframe, text="Год приобретения:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vars["acquire_year"] = tk.IntVar(value=2020)
        ttk.Spinbox(self.acquire_subframe, from_=2018, to=2030, textvariable=self.vars["acquire_year"], width=10).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(self.acquire_subframe, text="Начальная стоимость (₽):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.vars["S_initial"] = tk.DoubleVar(value=1000000)
        ttk.Entry(self.acquire_subframe, textvariable=self.vars["S_initial"], width=20).grid(row=1, column=1, sticky=tk.W, padx=(10, 0))

        self.acquire_subframe.pack_forget()

        def toggle_acquire():
            if self.vars["has_acquisition"].get():
                self.acquire_subframe.pack(fill=tk.X, pady=10)
            else:
                self.acquire_subframe.pack_forget()

        self.vars["has_acquisition"].trace_add("write", lambda *args: toggle_acquire())

        # ============ Вкладка 3: Разработка (упрощённая) ============
        develop_frame = ttk.LabelFrame(develop_tab, text="Параметры разработки", padding=15)
        develop_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.vars["has_development"] = tk.BooleanVar(value=False)
        ttk.Checkbutton(develop_frame, text="Ресурс был разработан", variable=self.vars["has_development"]).pack(anchor=tk.W, pady=5)

        self.develop_subframe = ttk.Frame(develop_frame)
        self.develop_subframe.pack(fill=tk.X, pady=10)

        ttk.Label(self.develop_subframe, text="Первый год разработки:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vars["first_dev_year"] = tk.IntVar(value=2020)
        ttk.Spinbox(self.develop_subframe, from_=2018, to=2030, textvariable=self.vars["first_dev_year"], width=10).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(self.develop_subframe, text="Количество лет разработки:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.vars["dev_years"] = tk.IntVar(value=1)
        ttk.Spinbox(self.develop_subframe, from_=1, to=3, textvariable=self.vars["dev_years"], width=10).grid(row=1, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(self.develop_subframe, text="Общая стоимость разработки (₽):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.vars["dev_total_cost"] = tk.DoubleVar(value=1000000)
        ttk.Entry(self.develop_subframe, textvariable=self.vars["dev_total_cost"], width=20).grid(row=2, column=1, sticky=tk.W, padx=(10, 0))

        self.develop_subframe.pack_forget()

        def toggle_develop():
            if self.vars["has_development"].get():
                self.develop_subframe.pack(fill=tk.X, pady=10)
            else:
                self.develop_subframe.pack_forget()

        self.vars["has_development"].trace_add("write", lambda *args: toggle_develop())

        # ============ Вкладка 4: Обслуживание (упрощённая) ============
        maintain_frame = ttk.LabelFrame(maintain_tab, text="Параметры обслуживания", padding=15)
        maintain_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.vars["has_maintenance"] = tk.BooleanVar(value=False)
        ttk.Checkbutton(maintain_frame, text="Ресурс обслуживается", variable=self.vars["has_maintenance"]).pack(anchor=tk.W, pady=5)

        self.maintain_subframe = ttk.Frame(maintain_frame)
        self.maintain_subframe.pack(fill=tk.X, pady=10)

        ttk.Label(self.maintain_subframe, text="Годовая стоимость обслуживания (₽):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vars["maintain_cost"] = tk.DoubleVar(value=500000)
        ttk.Entry(self.maintain_subframe, textvariable=self.vars["maintain_cost"], width=20).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        self.maintain_subframe.pack_forget()

        def toggle_maintain():
            if self.vars["has_maintenance"].get():
                self.maintain_subframe.pack(fill=tk.X, pady=10)
            else:
                self.maintain_subframe.pack_forget()

        self.vars["has_maintenance"].trace_add("write", lambda *args: toggle_maintain())

        # ============ Вкладка 5: Доходность ============
        profit_frame = ttk.LabelFrame(profit_tab, text="Параметры доходности", padding=15)
        profit_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(profit_frame, text="Прибыль в год (₽):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vars["profit_per_year"] = tk.DoubleVar(value=0)
        ttk.Entry(profit_frame, textvariable=self.vars["profit_per_year"], width=20).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        # ============ Кнопки ============
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        def on_save():
            name = self.vars["name"].get().strip()
            if not name:
                messagebox.showerror("Ошибка", "Введите название ресурса")
                return

            resource = {
                "id": None,
                "name": name,
                "category": self.vars["category"].get(),
                "rank": self.vars["rank"].get(),
                "first_exploitation_year": self.vars["first_expl_year"].get(),
                "current_exploitation_year": self.vars["current_expl_year"].get(),
                "T_plan": self.vars["T_plan"].get(),
                "acquisition": None,
                "development": None,
                "maintenance": None,
                "profit_per_year": self.vars["profit_per_year"].get()
            }

            # Приобретение
            if self.vars["has_acquisition"].get():
                resource["acquisition"] = {
                    "year": self.vars["acquire_year"].get(),
                    "S_initial": self.vars["S_initial"].get()
                }

            # Разработка (упрощённая)
            if self.vars["has_development"].get():
                total_cost = self.vars["dev_total_cost"].get()
                years = self.vars["dev_years"].get()
                # Распределяем стоимость по годам
                yearly_cost = total_cost / years if years > 0 else total_cost
                resource["development"] = {
                    "first_dev_year": self.vars["first_dev_year"].get(),
                    "years_count": years,
                    "n_per_year": [1] * years,
                    "salaries": [[yearly_cost] for _ in range(years)],
                    "contribs": [[0] for _ in range(years)],
                    "materials": [0] * years
                }

            # Обслуживание (упрощённое)
            if self.vars["has_maintenance"].get():
                resource["maintenance"] = {
                    "n_staff": 1,
                    "salaries": [self.vars["maintain_cost"].get()],
                    "contribs": [0],
                    "materials": 0
                }

            self.on_save_callback(resource)
            dialog.destroy()
            messagebox.showinfo("Успех", f"Ресурс '{name}' успешно добавлен!")

        ttk.Button(button_frame, text="Сохранить ресурс", command=on_save, style="Accent.TButton").pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        dialog.wait_window()

# Добавим в конец файла dialogs.py новый класс:

class DataViewDialog:
    """Диалог просмотра данных в БД"""

    def __init__(self, parent, data_manager):
        self.parent = parent
        self.data_manager = data_manager
        self.show()

    def show(self):
        """Показывает диалог просмотра данных"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Просмотр базы данных")
        dialog.geometry("1000x600")
        dialog.transient(self.parent)
        dialog.grab_set()

        # Центрируем
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (1000 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Панель вкладок для разных типов данных
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка: Ресурсы
        resources_frame = ttk.Frame(notebook)
        notebook.add(resources_frame, text="📦 Информационные ресурсы")

        # Таблица ресурсов
        tree_frame = ttk.Frame(resources_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tree = ttk.Treeview(tree_frame,
                            columns=("name", "category", "rank", "profit", "acquired", "developed", "maintained"),
                            show="tree headings", height=20)

        tree.heading("#0", text="ID")
        tree.heading("name", text="Название")
        tree.heading("category", text="Кат.")
        tree.heading("rank", text="Ранг")
        tree.heading("profit", text="Прибыль (₽)")
        tree.heading("acquired", text="Приобретён")
        tree.heading("developed", text="Разработан")
        tree.heading("maintained", text="Обслуживается")

        tree.column("#0", width=50)
        tree.column("name", width=300)
        tree.column("category", width=50)
        tree.column("rank", width=60)
        tree.column("profit", width=120)
        tree.column("acquired", width=100)
        tree.column("developed", width=100)
        tree.column("maintained", width=100)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Заполнение таблицы
        for res in self.data_manager.resources:
            tree.insert("", "end", text=str(res["id"]), values=(
                res["name"][:50],
                res["category"],
                res["rank"],
                f"{res.get('profit_per_year', 0):,}",
                "✓" if res.get("acquisition") else "✗",
                "✓" if res.get("development") else "✗",
                "✓" if res.get("maintenance") else "✗"
            ))

        # Вкладка: Статистика
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="📊 Статистика")

        stats_text = tk.Text(stats_frame, font=("Consolas", 10), wrap=tk.WORD)
        stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        stats = self.data_manager.get_statistics()
        stats_text.insert(tk.END, "=" * 50 + "\n")
        stats_text.insert(tk.END, "СТАТИСТИКА БАЗЫ ДАННЫХ\n")
        stats_text.insert(tk.END, "=" * 50 + "\n\n")
        stats_text.insert(tk.END, f"Всего ресурсов: {stats['total_resources']}\n")
        stats_text.insert(tk.END, f"  • 1-я категория: {stats['category_1_count']}\n")
        stats_text.insert(tk.END, f"  • 2-я категория: {stats['category_2_count']}\n\n")
        stats_text.insert(tk.END, f"Приобретённых ресурсов: {stats['acquired_count']}\n")
        stats_text.insert(tk.END, f"Разработанных ресурсов: {stats['developed_count']}\n")
        stats_text.insert(tk.END, f"Обслуживаемых ресурсов: {stats['maintained_count']}\n")
        stats_text.insert(tk.END, f"Прибыльных ресурсов: {stats['profitable_count']}\n\n")
        stats_text.insert(tk.END, f"Общая прибыль в год: {stats['total_profit']:,} ₽\n")
        stats_text.insert(tk.END, f"Средний ранг: {stats['avg_rank']:.2f}\n")
        stats_text.insert(tk.END, f"Диапазон рангов: {stats['min_rank']} - {stats['max_rank']}\n")

        stats_text.config(state=tk.DISABLED)

        # Кнопка закрытия
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=20, pady=10)
        ttk.Button(button_frame, text="Закрыть", command=dialog.destroy).pack(side=tk.RIGHT)

        dialog.wait_window()


class EditResourceDialog:
    """Диалог редактирования информационного ресурса"""

    def __init__(self, parent, resource: dict, on_save_callback):
        self.parent = parent
        self.resource = resource.copy()  # Создаём копию для редактирования
        self.original_resource = resource
        self.on_save_callback = on_save_callback
        self.result = None
        self.show()

    def show(self):
        """Показывает диалог редактирования ресурса"""
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Редактирование ресурса: {self.resource.get('name', '')}")
        dialog.geometry("950x750")
        dialog.transient(self.parent)
        dialog.grab_set()

        # Центрируем
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (950 // 2)
        y = (dialog.winfo_screenheight() // 2) - (750 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Создаём вкладки для разных групп параметров
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка 1: Основные параметры
        main_tab = ttk.Frame(notebook)
        notebook.add(main_tab, text="Основные параметры")

        # Вкладка 2: Приобретение
        acquire_tab = ttk.Frame(notebook)
        notebook.add(acquire_tab, text="Приобретение")

        # Вкладка 3: Разработка
        develop_tab = ttk.Frame(notebook)
        notebook.add(develop_tab, text="Разработка")

        # Вкладка 4: Обслуживание
        maintain_tab = ttk.Frame(notebook)
        notebook.add(maintain_tab, text="Обслуживание")

        # Вкладка 5: Доходность
        profit_tab = ttk.Frame(notebook)
        notebook.add(profit_tab, text="Доходность")

        # Словарь для хранения переменных
        self.vars = {}

        # ============ Вкладка 1: Основные параметры ============
        main_frame = ttk.LabelFrame(main_tab, text="Общая информация", padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ID (только для информации)
        ttk.Label(main_frame, text="ID ресурса:").grid(row=0, column=0, sticky=tk.W, pady=5)
        id_label = ttk.Label(main_frame, text=str(self.resource.get("id", "Новый")),
                             font=("Segoe UI", 10, "bold"))
        id_label.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Название ресурса
        ttk.Label(main_frame, text="Название ресурса:*").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.vars["name"] = tk.StringVar(value=self.resource.get("name", ""))
        name_entry = ttk.Entry(main_frame, textvariable=self.vars["name"], width=50)
        name_entry.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Ранг
        ttk.Label(main_frame, text="Ранг (1-10):*").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.vars["rank"] = tk.IntVar(value=self.resource.get("rank", 5))
        rank_spin = ttk.Spinbox(main_frame, from_=1, to=10, textvariable=self.vars["rank"], width=10)
        rank_spin.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Категория
        ttk.Label(main_frame, text="Категория:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.vars["category"] = tk.IntVar(value=self.resource.get("category", 1))
        ttk.Radiobutton(main_frame, text="1-я категория", variable=self.vars["category"], value=1).grid(row=3, column=1,
                                                                                                        sticky=tk.W,
                                                                                                        padx=(10, 0))
        ttk.Radiobutton(main_frame, text="2-я категория", variable=self.vars["category"], value=2).grid(row=3, column=2,
                                                                                                        sticky=tk.W,
                                                                                                        padx=(10, 0))

        # Годы эксплуатации
        ttk.Label(main_frame, text="Первый год эксплуатации:*").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.vars["first_expl_year"] = tk.IntVar(value=self.resource.get("first_exploitation_year", 2023))
        ttk.Spinbox(main_frame, from_=2018, to=2030, textvariable=self.vars["first_expl_year"], width=10).grid(row=4,
                                                                                                               column=1,
                                                                                                               sticky=tk.W,
                                                                                                               pady=5,
                                                                                                               padx=(10,
                                                                                                                     0))

        ttk.Label(main_frame, text="Текущий год эксплуатации:*").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.vars["current_expl_year"] = tk.IntVar(value=self.resource.get("current_exploitation_year", 2024))
        ttk.Spinbox(main_frame, from_=2018, to=2030, textvariable=self.vars["current_expl_year"], width=10).grid(row=5,
                                                                                                                 column=1,
                                                                                                                 sticky=tk.W,
                                                                                                                 pady=5,
                                                                                                                 padx=(
                                                                                                                     10,
                                                                                                                     0))

        ttk.Label(main_frame, text="Плановый срок (лет):*").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.vars["T_plan"] = tk.IntVar(value=self.resource.get("T_plan", 5))
        ttk.Spinbox(main_frame, from_=1, to=20, textvariable=self.vars["T_plan"], width=10).grid(row=6, column=1,
                                                                                                 sticky=tk.W, pady=5,
                                                                                                 padx=(10, 0))

        # Пояснение
        info_label = ttk.Label(main_frame, text="ℹ️ Примечание: поля, отмеченные *, обязательны для заполнения.",
                               foreground="gray")
        info_label.grid(row=7, column=0, columnspan=3, sticky=tk.W, pady=20)

        # ============ Вкладка 2: Приобретение ============
        acquire_frame = ttk.LabelFrame(acquire_tab,
                                       text="Параметры приобретения (заполните, если ресурс был приобретён)",
                                       padding=15)
        acquire_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        has_acq = self.resource.get("acquisition") is not None
        self.vars["has_acquisition"] = tk.BooleanVar(value=has_acq)
        ttk.Checkbutton(acquire_frame, text="Ресурс был приобретён (заполните данные ниже)",
                        variable=self.vars["has_acquisition"]).pack(anchor=tk.W, pady=5)

        self.acquire_frame = ttk.Frame(acquire_frame)
        self.acquire_frame.pack(fill=tk.X, pady=10)

        ttk.Label(self.acquire_frame, text="Год приобретения:").grid(row=0, column=0, sticky=tk.W, pady=5)
        acq_year = self.resource.get("acquisition", {}).get("year", 2020) if has_acq else 2020
        self.vars["acquire_year"] = tk.IntVar(value=acq_year)
        ttk.Spinbox(self.acquire_frame, from_=2018, to=2030, textvariable=self.vars["acquire_year"], width=10).grid(
            row=0, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(self.acquire_frame, text="Начальная стоимость (₽):").grid(row=1, column=0, sticky=tk.W, pady=5)
        acq_cost = self.resource.get("acquisition", {}).get("S_initial", 1000000) if has_acq else 1000000
        self.vars["S_initial"] = tk.DoubleVar(value=acq_cost)
        ttk.Entry(self.acquire_frame, textvariable=self.vars["S_initial"], width=20).grid(row=1, column=1, sticky=tk.W,
                                                                                          padx=(10, 0))

        if not has_acq:
            self.acquire_frame.pack_forget()

        def toggle_acquire():
            if self.vars["has_acquisition"].get():
                self.acquire_frame.pack(fill=tk.X, pady=10)
            else:
                self.acquire_frame.pack_forget()

        self.vars["has_acquisition"].trace_add("write", lambda *args: toggle_acquire())

        # ============ Вкладка 3: Разработка ============
        develop_frame = ttk.LabelFrame(develop_tab, text="Параметры разработки (заполните, если ресурс был разработан)",
                                       padding=15)
        develop_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        has_dev = self.resource.get("development") is not None
        self.vars["has_development"] = tk.BooleanVar(value=has_dev)
        ttk.Checkbutton(develop_frame, text="Ресурс был разработан (заполните данные ниже)",
                        variable=self.vars["has_development"]).pack(anchor=tk.W, pady=5)

        self.develop_frame = ttk.Frame(develop_frame)
        self.develop_frame.pack(fill=tk.X, pady=10)

        ttk.Label(self.develop_frame, text="Первый год разработки:").grid(row=0, column=0, sticky=tk.W, pady=5)
        first_dev = self.resource.get("development", {}).get("first_dev_year", 2020) if has_dev else 2020
        self.vars["first_dev_year"] = tk.IntVar(value=first_dev)
        ttk.Spinbox(self.develop_frame, from_=2018, to=2030, textvariable=self.vars["first_dev_year"], width=10).grid(
            row=0, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(self.develop_frame, text="Количество лет разработки:").grid(row=1, column=0, sticky=tk.W, pady=5)
        dev_years = self.resource.get("development", {}).get("years_count", 2) if has_dev else 2
        self.vars["dev_years"] = tk.IntVar(value=dev_years)
        dev_years_spin = ttk.Spinbox(self.develop_frame, from_=1, to=5, textvariable=self.vars["dev_years"], width=10)
        dev_years_spin.grid(row=1, column=1, sticky=tk.W, padx=(10, 0))

        # Фрейм для данных по годам
        self.dev_years_frame = ttk.Frame(self.develop_frame)
        self.dev_years_frame.grid(row=2, column=0, columnspan=2, pady=10)

        self.dev_year_frames = []
        self.dev_salaries_vars = []
        self.dev_contribs_vars = []
        self.dev_materials_vars = []

        # Инициализируем данные разработки, если они есть
        if has_dev:
            self.init_development_data()

        def update_dev_years(*args):
            self.update_dev_years_ui()

        self.vars["dev_years"].trace_add("write", update_dev_years)
        self.update_dev_years_ui()

        if not has_dev:
            self.develop_frame.pack_forget()

        def toggle_develop():
            if self.vars["has_development"].get():
                self.develop_frame.pack(fill=tk.X, pady=10)
                # Если разработка только что включена, инициализируем пустые данные
                if not hasattr(self, '_dev_initialized'):
                    self.update_dev_years_ui()
                    self._dev_initialized = True
            else:
                self.develop_frame.pack_forget()

        self.vars["has_development"].trace_add("write", lambda *args: toggle_develop())

        # ============ Вкладка 4: Обслуживание ============
        maintain_frame = ttk.LabelFrame(maintain_tab,
                                        text="Параметры обслуживания (заполните, если ресурс обслуживается)",
                                        padding=15)
        maintain_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        has_maint = self.resource.get("maintenance") is not None
        self.vars["has_maintenance"] = tk.BooleanVar(value=has_maint)
        ttk.Checkbutton(maintain_frame, text="Ресурс обслуживается (заполните данные ниже)",
                        variable=self.vars["has_maintenance"]).pack(anchor=tk.W, pady=5)

        self.maintain_frame = ttk.Frame(maintain_frame)
        self.maintain_frame.pack(fill=tk.X, pady=10)

        ttk.Label(self.maintain_frame, text="Количество сотрудников:").grid(row=0, column=0, sticky=tk.W, pady=5)
        maint_staff = self.resource.get("maintenance", {}).get("n_staff", 1) if has_maint else 1
        self.vars["maintain_staff"] = tk.IntVar(value=maint_staff)
        staff_spin = ttk.Spinbox(self.maintain_frame, from_=1, to=10, textvariable=self.vars["maintain_staff"],
                                 width=10)
        staff_spin.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        # Фрейм для зарплат
        self.maintain_staff_frame = ttk.Frame(self.maintain_frame)
        self.maintain_staff_frame.grid(row=1, column=0, columnspan=2, pady=10)

        self.maintain_salaries_vars = []
        self.maintain_contribs_vars = []

        ttk.Label(self.maintain_frame, text="Материалы (₽):").grid(row=2, column=0, sticky=tk.W, pady=5)
        maint_materials = self.resource.get("maintenance", {}).get("materials", 0) if has_maint else 0
        self.vars["maintain_materials"] = tk.DoubleVar(value=maint_materials)
        ttk.Entry(self.maintain_frame, textvariable=self.vars["maintain_materials"], width=20).grid(row=2, column=1,
                                                                                                    sticky=tk.W,
                                                                                                    padx=(10, 0))

        # Инициализируем данные обслуживания, если они есть
        if has_maint:
            self.init_maintenance_data()

        def update_maintain_staff(*args):
            self.update_maintain_staff_ui()

        self.vars["maintain_staff"].trace_add("write", update_maintain_staff)
        self.update_maintain_staff_ui()

        if not has_maint:
            self.maintain_frame.pack_forget()

        def toggle_maintain():
            if self.vars["has_maintenance"].get():
                self.maintain_frame.pack(fill=tk.X, pady=10)
                if not hasattr(self, '_maint_initialized'):
                    self.update_maintain_staff_ui()
                    self._maint_initialized = True
            else:
                self.maintain_frame.pack_forget()

        self.vars["has_maintenance"].trace_add("write", lambda *args: toggle_maintain())

        # ============ Вкладка 5: Доходность ============
        profit_frame = ttk.LabelFrame(profit_tab, text="Параметры доходности", padding=15)
        profit_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(profit_frame, text="Прибыль в год (₽):").grid(row=0, column=0, sticky=tk.W, pady=5)
        profit_value = self.resource.get("profit_per_year", 0)
        self.vars["profit_per_year"] = tk.DoubleVar(value=profit_value)
        profit_entry = ttk.Entry(profit_frame, textvariable=self.vars["profit_per_year"], width=20)
        profit_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        ttk.Label(profit_frame, text="(Если значение > 0, ресурс считается прибыльным)",
                  foreground="gray").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)

        if profit_value > 0:
            info_label = ttk.Label(profit_frame, text=f"✓ Текущая прибыль: {profit_value:,.0f} ₽ в год",
                                   foreground="green")
        else:
            info_label = ttk.Label(profit_frame, text="⚠ Текущая прибыль отсутствует (значение = 0)",
                                   foreground="orange")
        info_label.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=10)

        # Кнопки сохранения и отмены
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        def on_save():
            try:
                if not self.vars["name"].get().strip():
                    messagebox.showerror("Ошибка", "Название ресурса не может быть пустым")
                    return

                updated_resource = self.build_updated_resource()
                if updated_resource:
                    self.on_save_callback(self.original_resource["id"], updated_resource)
                    dialog.destroy()
                    messagebox.showinfo("Успех", f"Ресурс '{updated_resource['name']}' успешно обновлён!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")
                import traceback
                traceback.print_exc()

        ttk.Button(button_frame, text="Сохранить изменения", command=on_save, style="Accent.TButton").pack(
            side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        dialog.wait_window()

    def init_development_data(self):
        """Инициализирует данные разработки из ресурса"""
        dev_data = self.resource.get("development", {})
        self._dev_salaries = dev_data.get("salaries", [])
        self._dev_contribs = dev_data.get("contribs", [])
        self._dev_materials = dev_data.get("materials", [])
        self._dev_initialized = True

    def init_maintenance_data(self):
        """Инициализирует данные обслуживания из ресурса"""
        maint_data = self.resource.get("maintenance", {})
        self._maint_salaries = maint_data.get("salaries", [])
        self._maint_contribs = maint_data.get("contribs", [])
        self._maint_initialized = True

    def update_dev_years_ui(self):
        """Обновляет UI для ввода данных разработки"""
        # Очищаем старые фреймы
        for frame in self.dev_year_frames:
            frame.destroy()
        self.dev_year_frames.clear()
        self.dev_salaries_vars.clear()
        self.dev_contribs_vars.clear()
        self.dev_materials_vars.clear()

        years = self.vars["dev_years"].get()

        for year_idx in range(years):
            year_frame = ttk.LabelFrame(self.dev_years_frame, text=f"Год {year_idx + 1} разработки", padding=10)
            year_frame.pack(fill=tk.X, pady=5)
            self.dev_year_frames.append(year_frame)

            # Количество разработчиков в этом году
            ttk.Label(year_frame, text="Количество разработчиков:").grid(row=0, column=0, sticky=tk.W, pady=2)

            existing_n = 2
            if hasattr(self, '_dev_initialized') and year_idx < len(self._dev_salaries):
                existing_n = len(self._dev_salaries[year_idx])

            n_var = tk.IntVar(value=existing_n)
            n_spin = ttk.Spinbox(year_frame, from_=1, to=10, textvariable=n_var, width=10)
            n_spin.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
            self.dev_salaries_vars.append([])
            self.dev_contribs_vars.append([])

            # Фрейм для зарплат
            staff_frame = ttk.Frame(year_frame)
            staff_frame.grid(row=1, column=0, columnspan=2, pady=5)
            self.dev_year_frames.append(staff_frame)

            # Сохраняем информацию о количестве
            setattr(self, f"dev_n_{year_idx}", n_var)
            setattr(self, f"dev_staff_frame_{year_idx}", staff_frame)

            def make_updater(idx):
                return lambda *args: self.update_dev_staff_ui(idx)

            n_var.trace_add("write", make_updater(year_idx))

            # Материалы
            ttk.Label(year_frame, text="Материалы (₽):").grid(row=2, column=0, sticky=tk.W, pady=2)
            existing_mat = 0
            if hasattr(self, '_dev_initialized') and year_idx < len(self._dev_materials):
                existing_mat = self._dev_materials[year_idx]
            materials_var = tk.DoubleVar(value=existing_mat)
            ttk.Entry(year_frame, textvariable=materials_var, width=20).grid(row=2, column=1, sticky=tk.W, padx=(10, 0))
            self.dev_materials_vars.append(materials_var)

            # Инициализируем поля для сотрудников
            self.update_dev_staff_ui(year_idx)

    def update_dev_staff_ui(self, year_idx):
        """Обновляет UI для ввода зарплат разработчиков"""
        n = getattr(self, f"dev_n_{year_idx}").get()
        staff_frame = getattr(self, f"dev_staff_frame_{year_idx}")

        # Очищаем фрейм
        for widget in staff_frame.winfo_children():
            widget.destroy()

        self.dev_salaries_vars[year_idx] = []
        self.dev_contribs_vars[year_idx] = []

        for i in range(n):
            # Зарплата
            ttk.Label(staff_frame, text=f"З/п разработчика {i + 1}:").grid(row=i, column=0, sticky=tk.W, padx=5)
            existing_sal = 500000
            if hasattr(self, '_dev_initialized') and year_idx < len(self._dev_salaries) and i < len(
                    self._dev_salaries[year_idx]):
                existing_sal = self._dev_salaries[year_idx][i]
            salary_var = tk.DoubleVar(value=existing_sal)
            ttk.Entry(staff_frame, textvariable=salary_var, width=15).grid(row=i, column=1, padx=5)
            self.dev_salaries_vars[year_idx].append(salary_var)

            # Отчисления
            ttk.Label(staff_frame, text=f"Отчисления {i + 1}:").grid(row=i, column=2, sticky=tk.W, padx=5)
            existing_contrib = 130000
            if hasattr(self, '_dev_initialized') and year_idx < len(self._dev_contribs) and i < len(
                    self._dev_contribs[year_idx]):
                existing_contrib = self._dev_contribs[year_idx][i]
            contrib_var = tk.DoubleVar(value=existing_contrib)
            ttk.Entry(staff_frame, textvariable=contrib_var, width=15).grid(row=i, column=3, padx=5)
            self.dev_contribs_vars[year_idx].append(contrib_var)

    def update_maintain_staff_ui(self):
        """Обновляет UI для ввода данных обслуживающего персонала"""
        # Очищаем старые поля
        for widget in self.maintain_staff_frame.winfo_children():
            widget.destroy()

        self.maintain_salaries_vars.clear()
        self.maintain_contribs_vars.clear()

        n = self.vars["maintain_staff"].get()

        for i in range(n):
            # Зарплата
            ttk.Label(self.maintain_staff_frame, text=f"З/п сотрудника {i + 1}:").grid(row=i, column=0, sticky=tk.W,
                                                                                       pady=2)
            existing_sal = 500000
            if hasattr(self, '_maint_initialized') and i < len(self._maint_salaries):
                existing_sal = self._maint_salaries[i]
            salary_var = tk.DoubleVar(value=existing_sal)
            ttk.Entry(self.maintain_staff_frame, textvariable=salary_var, width=20).grid(row=i, column=1, sticky=tk.W,
                                                                                         padx=(10, 0))
            self.maintain_salaries_vars.append(salary_var)

            # Отчисления
            ttk.Label(self.maintain_staff_frame, text=f"Отчисления {i + 1}:").grid(row=i, column=2, sticky=tk.W, pady=2,
                                                                                   padx=(20, 0))
            existing_contrib = 130000
            if hasattr(self, '_maint_initialized') and i < len(self._maint_contribs):
                existing_contrib = self._maint_contribs[i]
            contrib_var = tk.DoubleVar(value=existing_contrib)
            ttk.Entry(self.maintain_staff_frame, textvariable=contrib_var, width=20).grid(row=i, column=3, sticky=tk.W,
                                                                                          padx=(10, 0))
            self.maintain_contribs_vars.append(contrib_var)

    def build_updated_resource(self):
        """Формирует обновлённый словарь ресурса из введённых данных"""
        resource = {
            "id": self.resource["id"],
            "name": self.vars["name"].get(),
            "category": self.vars["category"].get(),
            "rank": self.vars["rank"].get(),
            "first_exploitation_year": self.vars["first_expl_year"].get(),
            "current_exploitation_year": self.vars["current_expl_year"].get(),
            "T_plan": self.vars["T_plan"].get(),
            "acquisition": None,
            "development": None,
            "maintenance": None,
            "profit_per_year": self.vars["profit_per_year"].get()
        }

        # Приобретение
        if self.vars["has_acquisition"].get():
            resource["acquisition"] = {
                "year": self.vars["acquire_year"].get(),
                "S_initial": self.vars["S_initial"].get()
            }

        # Разработка
        if self.vars["has_development"].get():
            years = self.vars["dev_years"].get()
            salaries = []
            contribs = []
            materials = []

            for year_idx in range(years):
                year_salaries = [var.get() for var in self.dev_salaries_vars[year_idx]]
                year_contribs = [var.get() for var in self.dev_contribs_vars[year_idx]]
                year_materials = self.dev_materials_vars[year_idx].get()

                salaries.append(year_salaries)
                contribs.append(year_contribs)
                materials.append(year_materials)

            resource["development"] = {
                "first_dev_year": self.vars["first_dev_year"].get(),
                "years_count": years,
                "n_per_year": [len(salaries[i]) for i in range(years)],
                "salaries": salaries,
                "contribs": contribs,
                "materials": materials
            }

        # Обслуживание
        if self.vars["has_maintenance"].get():
            resource["maintenance"] = {
                "n_staff": self.vars["maintain_staff"].get(),
                "salaries": [var.get() for var in self.maintain_salaries_vars],
                "contribs": [var.get() for var in self.maintain_contribs_vars],
                "materials": self.vars["maintain_materials"].get()
            }

        return resource


class AddThreatDialog:
    """Диалог добавления новой угрозы с выбором из классификации"""

    def __init__(self, parent, on_save_callback):
        self.parent = parent
        self.on_save_callback = on_save_callback
        self.result = None
        self.show()

    def show(self):
        from data.threats_db import THREATS_CLASSIFICATION, VULNERABILITIES_FULL
        from gui.styles import AppStyles

        dialog = tk.Toplevel(self.parent)
        dialog.title("Добавление новой угрозы")
        dialog.geometry("800x700")  # Исправлено: было "800x700" с кавычками, но не было знака =
        dialog.transient(self.parent)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (800 // 2)
        y = (dialog.winfo_screenheight() // 2) - (700 // 2)
        dialog.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Выбор типа угрозы из классификации
        ttk.Label(main_frame, text="Выберите угрозу из классификации:", font=("Segoe UI", 10, "bold")).grid(row=0,
                                                                                                            column=0,
                                                                                                            columnspan=3,
                                                                                                            sticky=tk.W,
                                                                                                            pady=5)

        # Фрейм для выбора категории и угрозы
        select_frame = ttk.Frame(main_frame)
        select_frame.grid(row=1, column=0, columnspan=3, sticky=tk.W + tk.E, pady=5)

        # Категории угроз
        categories = ["Угрозы конфиденциальности ИР", "Угрозы целостности ИР", "Угрозы доступности ИР",
                      "Угрозы целостности средств"]
        self.category_var = tk.StringVar(value=categories[0])
        category_combo = ttk.Combobox(select_frame, textvariable=self.category_var, values=categories, width=35,
                                      state="readonly")
        category_combo.pack(side=tk.LEFT, padx=5)

        # Список угроз в выбранной категории
        self.threat_code_var = tk.StringVar()
        self.threat_combo = ttk.Combobox(select_frame, textvariable=self.threat_code_var, width=30, state="readonly")
        self.threat_combo.pack(side=tk.LEFT, padx=5)

        def update_threats_list(*args):
            category = self.category_var.get()
            from data.threats_db import get_threats_by_category
            threats = get_threats_by_category(category)
            threat_list = [f"{code} - {info['name'][:40]}" for code, info in threats.items()]
            self.threat_combo['values'] = threat_list

        self.category_var.trace_add("write", update_threats_list)
        update_threats_list()

        # Информация о выбранной угрозе
        info_frame = ttk.LabelFrame(main_frame, text="Информация о выбранной угрозе", padding=10)
        info_frame.grid(row=2, column=0, columnspan=3, sticky=tk.W + tk.E, pady=10)

        self.threat_info_text = tk.Text(info_frame, height=6, font=("Segoe UI", 9), wrap=tk.WORD, relief=tk.FLAT)
        self.threat_info_text.pack(fill=tk.BOTH, expand=True)

        def on_threat_select(*args):
            selection = self.threat_combo.get()
            if selection:
                code = selection.split(" - ")[0]
                from data.threats_db import get_threat_info
                info = get_threat_info(code)
                self.threat_info_text.delete(1.0, tk.END)
                self.threat_info_text.insert(1.0, f"Код: {code}\n")
                self.threat_info_text.insert(tk.END, f"Название: {info.get('name', '')}\n")
                self.threat_info_text.insert(tk.END, f"Повторяемость: {info.get('repeatability', '')}\n")
                self.threat_info_text.insert(tk.END, f"Описание: {info.get('description', '')}\n")

        self.threat_combo.bind("<<ComboboxSelected>>", on_threat_select)

        # Дополнительное описание (можно редактировать)
        ttk.Label(main_frame, text="Дополнительное описание (необязательно):").grid(row=3, column=0, sticky=tk.W,
                                                                                    pady=5)
        self.description_var = tk.StringVar()
        desc_entry = ttk.Entry(main_frame, textvariable=self.description_var, width=70)
        desc_entry.grid(row=3, column=1, columnspan=2, sticky=tk.W, pady=5, padx=(10, 0))

        # Выбор связанных уязвимостей
        vuln_frame = ttk.LabelFrame(main_frame, text="Связанные уязвимости (выберите из списка)", padding=10)
        vuln_frame.grid(row=4, column=0, columnspan=3, sticky=tk.W + tk.E + tk.N + tk.S, pady=10)
        main_frame.grid_rowconfigure(4, weight=1)
        vuln_frame.grid_rowconfigure(0, weight=1)
        vuln_frame.grid_columnconfigure(0, weight=1)

        # Фрейм для поиска по уязвимостям
        search_frame = ttk.Frame(vuln_frame)
        search_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=5)

        # Кнопки выбора
        btn_frame = ttk.Frame(vuln_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Выбрать все", command=self.select_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Снять все", command=self.deselect_all).pack(side=tk.LEFT, padx=5)

        # Список уязвимостей с прокруткой
        canvas = tk.Canvas(vuln_frame)
        scrollbar = ttk.Scrollbar(vuln_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Чекбоксы для уязвимостей (группируем по типам)
        self.vuln_vars = {}
        self.vuln_frames = {}

        # Группируем уязвимости по типам
        vuln_by_type = {}
        for vuln_code, vuln_desc in VULNERABILITIES_FULL.items():
            v_type = vuln_code.split('.')[0]
            if v_type not in vuln_by_type:
                vuln_by_type[v_type] = []
            vuln_by_type[v_type].append((vuln_code, vuln_desc))

        row = 0
        type_names = {"1": "Физические", "2": "Организационные", "3": "Технические", "4": "Программные",
                      "5": "Программно-аппаратные"}

        for v_type in sorted(vuln_by_type.keys()):
            type_frame = ttk.Frame(scrollable_frame)
            type_frame.grid(row=row, column=0, sticky=tk.W + tk.E, pady=(10, 0))
            ttk.Label(type_frame, text=f"Тип {v_type} - {type_names.get(v_type, '')}:",
                      font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
            row += 1

            for vuln_code, vuln_desc in vuln_by_type[v_type]:
                var_frame = ttk.Frame(scrollable_frame)
                var_frame.grid(row=row, column=0, sticky=tk.W, pady=2)

                var = tk.BooleanVar(value=False)
                cb = ttk.Checkbutton(var_frame, text=vuln_code, variable=var, width=10)
                cb.pack(side=tk.LEFT)

                desc_label = ttk.Label(var_frame, text=vuln_desc[:60], foreground="gray", font=("Segoe UI", 8))
                desc_label.pack(side=tk.LEFT, padx=(10, 0))

                self.vuln_vars[vuln_code] = var
                self.vuln_frames[vuln_code] = var_frame
                row += 1

        # Функция поиска
        def on_search(*args):
            search_text = self.search_var.get().lower()
            for vuln, frame in self.vuln_frames.items():
                if search_text in vuln.lower():
                    frame.grid()
                else:
                    frame.grid_remove()

        self.search_var.trace_add("write", on_search)

        # Счётчик выбранных
        self.selected_count_label = ttk.Label(main_frame, text="Выбрано уязвимостей: 0", foreground="orange")
        self.selected_count_label.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=5)

        def update_selected_count(*args):
            count = sum(1 for var in self.vuln_vars.values() if var.get())
            self.selected_count_label.config(text=f"Выбрано уязвимостей: {count}")
            self.selected_count_label.config(foreground="green" if count > 0 else "orange")

        for var in self.vuln_vars.values():
            var.trace_add("write", update_selected_count)

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=20)

        def on_save():
            selection = self.threat_combo.get()
            if not selection:
                messagebox.showerror("Ошибка", "Выберите угрозу из классификации")
                return

            code = selection.split(" - ")[0]
            from data.threats_db import get_threat_info
            threat_info = get_threat_info(code)

            description = self.description_var.get().strip()
            if not description:
                description = threat_info.get("description", "")

            selected_vulns = [vuln for vuln, var in self.vuln_vars.items() if var.get()]

            threat_data = {
                "code": code,
                "name": threat_info.get("name", ""),
                "category": threat_info.get("category", ""),
                "repeatability": threat_info.get("repeatability", 0),
                "description": description,
                "vulnerabilities": selected_vulns
            }

            self.on_save_callback(threat_data)
            dialog.destroy()
            messagebox.showinfo("Успех",
                                f"Угроза '{code} - {threat_info.get('name', '')}' успешно добавлена!\nСвязано уязвимостей: {len(selected_vulns)}")

        ttk.Button(button_frame, text="Сохранить", command=on_save, style="Accent.TButton").pack(side=tk.RIGHT,
                                                                                                 padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        main_frame.grid_rowconfigure(4, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)

        dialog.wait_window()

    def select_all(self):
        for vuln, var in self.vuln_vars.items():
            if self.vuln_frames[vuln].winfo_viewable():
                var.set(True)

    def deselect_all(self):
        for vuln, var in self.vuln_vars.items():
            if self.vuln_frames[vuln].winfo_viewable():
                var.set(False)


class EditThreatDialog:
    """Диалог редактирования угрозы"""

    def __init__(self, parent, threat_code, threat_data, on_save_callback):
        self.parent = parent
        self.threat_code = threat_code
        self.threat_data = threat_data.copy()
        self.on_save_callback = on_save_callback
        self.show()

    def show(self):
        from data.threats_db import VULNERABILITIES_FULL, get_threat_info
        from gui.styles import AppStyles

        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Редактирование угрозы: {self.threat_code}")
        dialog.geometry("800x700")
        dialog.transient(self.parent)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (800 // 2)
        y = (dialog.winfo_screenheight() // 2) - (700 // 2)
        dialog.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Информация об угрозе
        info_frame = ttk.LabelFrame(main_frame, text="Информация об угрозе", padding=10)
        info_frame.grid(row=0, column=0, columnspan=3, sticky=tk.W + tk.E, pady=5)

        threat_info = get_threat_info(self.threat_code)

        info_text = f"Код: {self.threat_code}\n"
        info_text += f"Название: {threat_info.get('name', self.threat_data.get('name', ''))}\n"
        info_text += f"Категория: {threat_info.get('category', self.threat_data.get('category', ''))}\n"
        info_text += f"Повторяемость: {threat_info.get('repeatability', self.threat_data.get('repeatability', ''))}\n"

        info_label = ttk.Label(info_frame, text=info_text, font=("Segoe UI", 10))
        info_label.pack(anchor=tk.W)

        # Описание (можно редактировать)
        ttk.Label(main_frame, text="Описание угрозы:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar(
            value=self.threat_data.get("description", threat_info.get("description", "")))
        desc_entry = ttk.Entry(main_frame, textvariable=self.description_var, width=70)
        desc_entry.grid(row=1, column=1, columnspan=2, sticky=tk.W, pady=5, padx=(10, 0))

        # Выбор связанных уязвимостей
        vuln_frame = ttk.LabelFrame(main_frame, text="Связанные уязвимости", padding=10)
        vuln_frame.grid(row=2, column=0, columnspan=3, sticky=tk.W + tk.E + tk.N + tk.S, pady=10)
        main_frame.grid_rowconfigure(2, weight=1)
        vuln_frame.grid_rowconfigure(0, weight=1)
        vuln_frame.grid_columnconfigure(0, weight=1)

        # Фрейм для поиска
        search_frame = ttk.Frame(vuln_frame)
        search_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=5)

        btn_frame = ttk.Frame(vuln_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Выбрать все", command=self.select_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Снять все", command=self.deselect_all).pack(side=tk.LEFT, padx=5)

        canvas = tk.Canvas(vuln_frame)
        scrollbar = ttk.Scrollbar(vuln_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Существующие уязвимости
        existing_vulns = set(self.threat_data.get("vulnerabilities", []))

        self.vuln_vars = {}
        self.vuln_frames = {}

        vuln_by_type = {}
        for vuln_code, vuln_desc in VULNERABILITIES_FULL.items():
            v_type = vuln_code.split('.')[0]
            if v_type not in vuln_by_type:
                vuln_by_type[v_type] = []
            vuln_by_type[v_type].append((vuln_code, vuln_desc))

        row = 0
        type_names = {"1": "Физические", "2": "Организационные", "3": "Технические", "4": "Программные",
                      "5": "Программно-аппаратные"}

        for v_type in sorted(vuln_by_type.keys()):
            type_frame = ttk.Frame(scrollable_frame)
            type_frame.grid(row=row, column=0, sticky=tk.W + tk.E, pady=(10, 0))
            ttk.Label(type_frame, text=f"Тип {v_type} - {type_names.get(v_type, '')}:",
                      font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
            row += 1

            for vuln_code, vuln_desc in vuln_by_type[v_type]:
                var_frame = ttk.Frame(scrollable_frame)
                var_frame.grid(row=row, column=0, sticky=tk.W, pady=2)

                var = tk.BooleanVar(value=vuln_code in existing_vulns)
                cb = ttk.Checkbutton(var_frame, text=vuln_code, variable=var, width=10)
                cb.pack(side=tk.LEFT)

                desc_label = ttk.Label(var_frame, text=vuln_desc[:60], foreground="gray", font=("Segoe UI", 8))
                desc_label.pack(side=tk.LEFT, padx=(10, 0))

                self.vuln_vars[vuln_code] = var
                self.vuln_frames[vuln_code] = var_frame
                row += 1

        def on_search(*args):
            search_text = self.search_var.get().lower()
            for vuln, frame in self.vuln_frames.items():
                if search_text in vuln.lower():
                    frame.grid()
                else:
                    frame.grid_remove()

        self.search_var.trace_add("write", on_search)

        self.selected_count_label = ttk.Label(main_frame, text=f"Выбрано уязвимостей: {len(existing_vulns)}",
                                              foreground="green")
        self.selected_count_label.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=5)

        def update_selected_count(*args):
            count = sum(1 for var in self.vuln_vars.values() if var.get())
            self.selected_count_label.config(text=f"Выбрано уязвимостей: {count}")
            self.selected_count_label.config(foreground="green" if count > 0 else "orange")

        for var in self.vuln_vars.values():
            var.trace_add("write", update_selected_count)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=20)

        def on_save():
            description = self.description_var.get().strip()
            selected_vulns = [vuln for vuln, var in self.vuln_vars.items() if var.get()]

            threat_data = {
                "code": self.threat_code,
                "name": threat_info.get("name", ""),
                "category": threat_info.get("category", ""),
                "repeatability": threat_info.get("repeatability", 0),
                "description": description,
                "vulnerabilities": selected_vulns
            }

            self.on_save_callback(threat_data)
            dialog.destroy()
            messagebox.showinfo("Успех", f"Угроза '{self.threat_code}' успешно обновлена!")

        ttk.Button(button_frame, text="Сохранить", command=on_save, style="Accent.TButton").pack(side=tk.RIGHT,
                                                                                                 padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)

        dialog.wait_window()

    def select_all(self):
        for vuln, var in self.vuln_vars.items():
            if self.vuln_frames[vuln].winfo_viewable():
                var.set(True)

    def deselect_all(self):
        for vuln, var in self.vuln_vars.items():
            if self.vuln_frames[vuln].winfo_viewable():
                var.set(False)


class AddMechanismDialog:
    """Диалог добавления нового механизма защиты"""

    def __init__(self, parent, on_save_callback):
        self.parent = parent
        self.on_save_callback = on_save_callback
        self.show()

    def show(self):
        from data.mechanisms_db import CHARACTERISTICS_META, get_next_mechanism_id

        dialog = tk.Toplevel(self.parent)
        dialog.title("Добавление механизма защиты")
        dialog.geometry("700x600")
        dialog.transient(self.parent)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (700 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ID механизма (автоматически)
        next_id = get_next_mechanism_id()
        ttk.Label(main_frame, text=f"ID механизма: {next_id} (будет присвоен автоматически)").grid(row=0, column=0,
                                                                                                   columnspan=2,
                                                                                                   sticky=tk.W, pady=5)

        # Название механизма
        ttk.Label(main_frame, text="Название механизма:*").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=50)
        name_entry.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Описание
        ttk.Label(main_frame, text="Описание:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.desc_var = tk.StringVar()
        desc_entry = ttk.Entry(main_frame, textvariable=self.desc_var, width=50)
        desc_entry.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Выбор характеристик
        ttk.Label(main_frame, text="Характеристики механизма:").grid(row=3, column=0, sticky=tk.W, pady=5)

        chars_frame = ttk.LabelFrame(main_frame, text="Выберите характеристики", padding=10)
        chars_frame.grid(row=4, column=0, columnspan=2, sticky=tk.W + tk.E + tk.N + tk.S, pady=10)
        main_frame.grid_rowconfigure(4, weight=1)

        # Фрейм для поиска
        search_frame = ttk.Frame(chars_frame)
        search_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=5)

        # Кнопки выбора
        btn_frame = ttk.Frame(chars_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Выбрать все", command=self.select_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Снять все", command=self.deselect_all).pack(side=tk.LEFT, padx=5)

        # Список характеристик
        canvas = tk.Canvas(chars_frame)
        scrollbar = ttk.Scrollbar(chars_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.char_vars = {}
        self.char_frames = {}

        for char_id, char_info in sorted(CHARACTERISTICS_META.items()):
            var_frame = ttk.Frame(scrollable_frame)
            var_frame.pack(fill=tk.X, pady=2)

            var = tk.BooleanVar(value=False)
            cb = ttk.Checkbutton(var_frame, text=char_id, variable=var, width=8)
            cb.pack(side=tk.LEFT)

            name_label = ttk.Label(var_frame, text=f"{char_info['name']} (вес: {char_info['weight']})",
                                   foreground="gray", font=("Segoe UI", 8))
            name_label.pack(side=tk.LEFT, padx=(10, 0))

            self.char_vars[char_id] = var
            self.char_frames[char_id] = var_frame

        def on_search(*args):
            search_text = self.search_var.get().lower()
            for char_id, frame in self.char_frames.items():
                if search_text in char_id.lower() or search_text in CHARACTERISTICS_META[char_id]['name'].lower():
                    frame.pack(fill=tk.X, pady=2)
                else:
                    frame.pack_forget()

        self.search_var.trace_add("write", on_search)

        # Счётчик выбранных
        self.selected_count_label = ttk.Label(main_frame, text="Выбрано характеристик: 0", foreground="orange")
        self.selected_count_label.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=5)

        def update_selected_count(*args):
            count = sum(1 for var in self.char_vars.values() if var.get())
            self.selected_count_label.config(text=f"Выбрано характеристик: {count}")
            self.selected_count_label.config(foreground="green" if count > 0 else "orange")

        for var in self.char_vars.values():
            var.trace_add("write", update_selected_count)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)

        def on_save():
            name = self.name_var.get().strip()
            if not name:
                messagebox.showerror("Ошибка", "Введите название механизма")
                return

            selected_chars = [char for char, var in self.char_vars.items() if var.get()]

            mechanism_data = {
                "id": next_id,
                "name": name,
                "description": self.desc_var.get().strip(),
                "characteristics": selected_chars
            }

            self.on_save_callback(mechanism_data)
            dialog.destroy()
            messagebox.showinfo("Успех", f"Механизм '{name}' успешно добавлен!")

        ttk.Button(button_frame, text="Сохранить", command=on_save, style="Accent.TButton").pack(side=tk.RIGHT,
                                                                                                 padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        main_frame.grid_rowconfigure(4, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)

        dialog.wait_window()

    def select_all(self):
        for var in self.char_vars.values():
            var.set(True)

    def deselect_all(self):
        for var in self.char_vars.values():
            var.set(False)


class EditMechanismDialog:
    """Диалог редактирования механизма защиты"""

    def __init__(self, parent, mech_id, mech_data, on_save_callback):
        self.parent = parent
        self.mech_id = mech_id
        self.mech_data = mech_data.copy()
        self.on_save_callback = on_save_callback
        self.show()

    def show(self):
        from data.mechanisms_db import CHARACTERISTICS_META

        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Редактирование механизма: {self.mech_data.get('name', '')}")
        dialog.geometry("700x600")
        dialog.transient(self.parent)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (700 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ID механизма
        ttk.Label(main_frame, text=f"ID механизма: {self.mech_id}").grid(row=0, column=0, sticky=tk.W, pady=5)

        # Название механизма
        ttk.Label(main_frame, text="Название механизма:*").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar(value=self.mech_data.get("name", ""))
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=50)
        name_entry.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Описание
        ttk.Label(main_frame, text="Описание:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.desc_var = tk.StringVar(value=self.mech_data.get("description", ""))
        desc_entry = ttk.Entry(main_frame, textvariable=self.desc_var, width=50)
        desc_entry.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # Выбор характеристик
        ttk.Label(main_frame, text="Характеристики механизма:").grid(row=3, column=0, sticky=tk.W, pady=5)

        chars_frame = ttk.LabelFrame(main_frame, text="Выберите характеристики", padding=10)
        chars_frame.grid(row=4, column=0, columnspan=2, sticky=tk.W + tk.E + tk.N + tk.S, pady=10)
        main_frame.grid_rowconfigure(4, weight=1)

        # Фрейм для поиска
        search_frame = ttk.Frame(chars_frame)
        search_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=5)

        btn_frame = ttk.Frame(chars_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Выбрать все", command=self.select_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Снять все", command=self.deselect_all).pack(side=tk.LEFT, padx=5)

        canvas = tk.Canvas(chars_frame)
        scrollbar = ttk.Scrollbar(chars_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        existing_chars = set(self.mech_data.get("characteristics", []))

        self.char_vars = {}
        self.char_frames = {}

        for char_id, char_info in sorted(CHARACTERISTICS_META.items()):
            var_frame = ttk.Frame(scrollable_frame)
            var_frame.pack(fill=tk.X, pady=2)

            var = tk.BooleanVar(value=char_id in existing_chars)
            cb = ttk.Checkbutton(var_frame, text=char_id, variable=var, width=8)
            cb.pack(side=tk.LEFT)

            name_label = ttk.Label(var_frame, text=f"{char_info['name']} (вес: {char_info['weight']})",
                                   foreground="gray", font=("Segoe UI", 8))
            name_label.pack(side=tk.LEFT, padx=(10, 0))

            self.char_vars[char_id] = var
            self.char_frames[char_id] = var_frame

        def on_search(*args):
            search_text = self.search_var.get().lower()
            for char_id, frame in self.char_frames.items():
                if search_text in char_id.lower() or search_text in CHARACTERISTICS_META[char_id]['name'].lower():
                    frame.pack(fill=tk.X, pady=2)
                else:
                    frame.pack_forget()

        self.search_var.trace_add("write", on_search)

        self.selected_count_label = ttk.Label(main_frame, text=f"Выбрано характеристик: {len(existing_chars)}",
                                              foreground="green")
        self.selected_count_label.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=5)

        def update_selected_count(*args):
            count = sum(1 for var in self.char_vars.values() if var.get())
            self.selected_count_label.config(text=f"Выбрано характеристик: {count}")
            self.selected_count_label.config(foreground="green" if count > 0 else "orange")

        for var in self.char_vars.values():
            var.trace_add("write", update_selected_count)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)

        def on_save():
            name = self.name_var.get().strip()
            if not name:
                messagebox.showerror("Ошибка", "Введите название механизма")
                return

            selected_chars = [char for char, var in self.char_vars.items() if var.get()]

            mechanism_data = {
                "id": self.mech_id,
                "name": name,
                "description": self.desc_var.get().strip(),
                "characteristics": selected_chars
            }

            print(f"\n=== СОХРАНЕНИЕ МЕХАНИЗМА ===")
            print(f"ID: {self.mech_id}")
            print(f"Название: {name}")
            print(f"Выбранные характеристики: {selected_chars}")

            self.on_save_callback(mechanism_data)
            dialog.destroy()
            messagebox.showinfo("Успех", f"Механизм '{name}' успешно обновлён!")

        ttk.Button(button_frame, text="Сохранить", command=on_save, style="Accent.TButton").pack(side=tk.RIGHT,
                                                                                                 padx=(10, 0))
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT)

        main_frame.grid_rowconfigure(4, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)

        dialog.wait_window()

    def select_all(self):
        for var in self.char_vars.values():
            var.set(True)

    def deselect_all(self):
        for var in self.char_vars.values():
            var.set(False)