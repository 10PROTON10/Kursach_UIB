"""
Стили и темы оформления для GUI
"""

import tkinter as tk
from tkinter import ttk, font


class AppStyles:
    """Класс для управления стилями приложения"""

    # Цветовая схема
    COLORS = {
        "primary": "#2c3e50",  # Тёмно-синий
        "secondary": "#34495e",  # Серо-синий
        "accent": "#3498db",  # Голубой
        "success": "#27ae60",  # Зелёный
        "warning": "#f39c12",  # Оранжевый
        "danger": "#e74c3c",  # Красный
        "info": "#1abc9c",  # Бирюзовый
        "light": "#ecf0f1",  # Светло-серый
        "dark": "#2c3e50",  # Тёмный
        "white": "#ffffff",  # Белый
        "black": "#333333",  # Чёрный
        "bg": "#f5f6fa",  # Фоновый
        "frame_bg": "#ffffff",  # Фон фрейма
        "tree_bg": "#ffffff",  # Фон дерева/таблицы
        "tree_select": "#d4e6f1",  # Выделение в таблице
    }

    # Шрифты
    FONTS = {
        "title": ("Segoe UI", 16, "bold"),
        "heading": ("Segoe UI", 12, "bold"),
        "subheading": ("Segoe UI", 11, "bold"),
        "normal": ("Segoe UI", 10),
        "small": ("Segoe UI", 9),
        "button": ("Segoe UI", 10, "bold"),
        "code": ("Consolas", 9),
    }

    @classmethod
    def setup_styles(cls):
        """Настройка стилей ttk"""
        style = ttk.Style()

        # Главное окно
        style.configure("TFrame", background=cls.COLORS["bg"])
        style.configure("TLabelframe", background=cls.COLORS["bg"],
                        foreground=cls.COLORS["primary"])
        style.configure("TLabelframe.Label", background=cls.COLORS["bg"],
                        foreground=cls.COLORS["primary"], font=cls.FONTS["heading"])

        # Кнопки
        style.configure("TButton", font=cls.FONTS["button"],
                        padding=(10, 5), background=cls.COLORS["accent"])
        style.map("TButton",
                  background=[("active", "#2980b9"), ("pressed", "#21618c")])

        # Акцентная кнопка
        style.configure("Accent.TButton", font=cls.FONTS["button"],
                        padding=(15, 8), background=cls.COLORS["success"])
        style.map("Accent.TButton",
                  background=[("active", "#219a52"), ("pressed", "#1e8449")])

        # Опасная кнопка
        style.configure("Danger.TButton", font=cls.FONTS["button"],
                        padding=(10, 5), background=cls.COLORS["danger"])
        style.map("Danger.TButton",
                  background=[("active", "#c0392b"), ("pressed", "#a93226")])

        # Метки
        style.configure("TLabel", background=cls.COLORS["bg"],
                        foreground=cls.COLORS["dark"], font=cls.FONTS["normal"])
        style.configure("Title.TLabel", font=cls.FONTS["title"],
                        foreground=cls.COLORS["primary"], background=cls.COLORS["bg"])
        style.configure("Heading.TLabel", font=cls.FONTS["heading"],
                        foreground=cls.COLORS["secondary"], background=cls.COLORS["bg"])
        style.configure("Success.TLabel", foreground=cls.COLORS["success"],
                        font=cls.FONTS["heading"])
        style.configure("Danger.TLabel", foreground=cls.COLORS["danger"],
                        font=cls.FONTS["heading"])
        style.configure("Warning.TLabel", foreground=cls.COLORS["warning"],
                        font=cls.FONTS["heading"])

        # Treeview (таблицы)
        style.configure("Treeview", background=cls.COLORS["tree_bg"],
                        foreground=cls.COLORS["black"], fieldbackground=cls.COLORS["tree_bg"],
                        font=cls.FONTS["small"], rowheight=25)
        style.configure("Treeview.Heading", font=cls.FONTS["heading"],
                        background=cls.COLORS["primary"], foreground=cls.COLORS["white"])
        style.map("Treeview.Heading",
                  background=[("active", cls.COLORS["accent"])])

        # Прогресс-бар
        style.configure("TProgressbar", background=cls.COLORS["accent"],
                        troughcolor=cls.COLORS["light"])

        # Вкладки
        style.configure("TNotebook", background=cls.COLORS["bg"])
        style.configure("TNotebook.Tab", font=cls.FONTS["heading"],
                        padding=(15, 5), background=cls.COLORS["light"])
        style.map("TNotebook.Tab",
                  background=[("selected", cls.COLORS["accent"])],
                  foreground=[("selected", cls.COLORS["white"])])

        # Поля ввода
        style.configure("TEntry", fieldbackground=cls.COLORS["white"],
                        foreground=cls.COLORS["black"], font=cls.FONTS["normal"])
        style.configure("TCombobox", fieldbackground=cls.COLORS["white"],
                        foreground=cls.COLORS["black"])

        # Разделитель
        style.configure("TSeparator", background=cls.COLORS["light"])

    @classmethod
    def create_header_frame(cls, parent, title: str):
        """Создаёт шапку с заголовком"""
        frame = tk.Frame(parent, bg=cls.COLORS["primary"], height=70)
        frame.pack(fill=tk.X)
        frame.pack_propagate(False)

        title_label = tk.Label(frame, text=title, font=cls.FONTS["title"],
                               bg=cls.COLORS["primary"], fg=cls.COLORS["white"])
        title_label.pack(side=tk.LEFT, padx=20, pady=20)

        return frame

    @classmethod
    def create_info_box(cls, parent, text: str, box_type: str = "info"):
        """Создаёт информационный блок"""
        colors = {
            "info": (cls.COLORS["info"], cls.COLORS["white"]),
            "success": (cls.COLORS["success"], cls.COLORS["white"]),
            "warning": (cls.COLORS["warning"], cls.COLORS["white"]),
            "danger": (cls.COLORS["danger"], cls.COLORS["white"]),
        }
        bg, fg = colors.get(box_type, colors["info"])

        frame = tk.Frame(parent, bg=bg, bd=1, relief=tk.RAISED)
        label = tk.Label(frame, text=text, font=cls.FONTS["normal"],
                         bg=bg, fg=fg, padx=10, pady=5)
        label.pack()

        return frame

    @classmethod
    def create_card_frame(cls, parent, title: str = None):
        """Создаёт карточку (рамку с заголовком)"""
        frame = tk.Frame(parent, bg=cls.COLORS["frame_bg"],
                         bd=1, relief=tk.RAISED, padx=10, pady=10)

        if title:
            title_label = tk.Label(frame, text=title, font=cls.FONTS["heading"],
                                   bg=cls.COLORS["frame_bg"], fg=cls.COLORS["primary"])
            title_label.pack(anchor=tk.W, pady=(0, 10))

        return frame

    @classmethod
    def create_stat_label(cls, parent, label: str, value: str, color: str = None):
        """Создаёт метку со статистикой"""
        frame = tk.Frame(parent, bg=cls.COLORS["frame_bg"])

        label_widget = tk.Label(frame, text=label + ":", font=cls.FONTS["normal"],
                                bg=cls.COLORS["frame_bg"], fg=cls.COLORS["dark"])
        label_widget.pack(side=tk.LEFT)

        if color is None:
            color = cls.COLORS["accent"]

        value_widget = tk.Label(frame, text=value, font=cls.FONTS["heading"],
                                bg=cls.COLORS["frame_bg"], fg=color)
        value_widget.pack(side=tk.LEFT, padx=(5, 0))

        return frame

    @classmethod
    def setup_styles(cls):
        """Настройка стилей ttk"""
        style = ttk.Style()

        # Стиль для опасных кнопок (меньше)
        style.configure("Danger.TButton",
                        font=("Segoe UI", 9),
                        padding=(8, 4))

        # Стиль для обычных кнопок (меньше)
        style.configure("TButton",
                        font=("Segoe UI", 9),
                        padding=(6, 4))
