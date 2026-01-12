import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

import psycopg2

from gym_diary_app.analysis import show_charts
from models import WorkoutSet
from database.repository.exircise_repository import ExerciseRepository
from utils import validate_date
from datetime import datetime
from analysis import workout_sets_to_df


class GymDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Дневник спортсмена")
        self.workout_sets = ExerciseRepository.select_workout_sets()

        # --- Ввод подхода ---
        tk.Label(root, text="Дата (YYYY-MM-DD)").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = tk.Entry(root)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(root, text="Группа мышц").grid(row=1, column=0, padx=5, pady=5)
        muscle_groups = ExerciseRepository.select_muscle_groups()
        self.muscle_group_combo = ttk.Combobox(
            root,
            values=muscle_groups,
            state="readonly",
            width=17
        )
        self.muscle_group_combo.grid(row=1, column=1, padx=5, pady=5)
        self.muscle_group_combo.bind('<<ComboboxSelected>>', self.on_muscle_group_selected)

        tk.Label(root, text="Упражнение").grid(row=2, column=0, padx=5, pady=5)
        self.exercises_combo = ttk.Combobox(
            root,
            values=[],
            state="readonly",
            width=50
        )
        self.exercises_combo.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(root, text="Номер подхода").grid(row=3, column=0, padx=5, pady=5)
        self.set_number_entry = tk.Entry(root)
        self.set_number_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(root, text="Вес").grid(row=4, column=0, padx=5, pady=5)
        self.weight_entry = tk.Entry(root)
        self.weight_entry.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(root, text="Количество повторений").grid(row=5, column=0, padx=5, pady=5)
        self.reps_entry = tk.Entry(root)
        self.reps_entry.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(root, text="Примечание").grid(row=6, column=0, padx=5, pady=5)
        self.notes_entry = tk.Entry(root)
        self.notes_entry.grid(row=6, column=1, padx=5, pady=5)

        # Кнопки
        tk.Button(root, text="Добавить подход", command=self.add_workout_set, width=60, bg="lightgreen",
                  fg="black").grid(row=7, column=0, columnspan=2, pady=5)
        tk.Button(root, text="Аналитика", width=45, bg="lightblue", fg="black", command=self.analyze).grid(row=7,
                                                                                                           column=1,
                                                                                                           columnspan=2,
                                                                                                           padx=(330,
                                                                                                                 350),
                                                                                                           pady=5)
        tk.Button(root, text="Удалить выбранный подход", command=self.delete_workout_set, bg="lightcoral",
                  fg="black", width=45).grid(row=7, column=2, columnspan=1, padx=(350, 0), pady=5)

        # --- Таблица для подходов ---
        columns = ("id", "date", "name", "set_num", "weight", "reps", "notes")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
        self.tree.grid(row=0, column=2, rowspan=7, padx=10, pady=5)

        # Заголовки таблицы
        self.tree.heading("id", text="id")
        self.tree.heading("date", text="Дата")
        self.tree.heading("name", text="Упражнение")
        self.tree.heading("set_num", text="Подход")
        self.tree.heading("weight", text="Вес")
        self.tree.heading("reps", text="Повторений")
        self.tree.heading("notes", text="Примечание")

        # Размер колонок
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("date", width=90, anchor="center")
        self.tree.column("name", width=250, anchor="center")
        self.tree.column("set_num", width=60, anchor="center")
        self.tree.column("weight", width=80, anchor="center")
        self.tree.column("reps", width=100, anchor="center")
        self.tree.column("notes", width=150, anchor="center")

        self.update_tree()

    def on_muscle_group_selected(self, event):
        """Функция для отображения упражнений в зависимости от выбранной группы мышц"""
        selected_group = self.muscle_group_combo.get()
        exercises = ExerciseRepository.select_exercises_by_muscle_group(selected_group)
        self.exercises_combo["values"] = exercises
        self.exercises_combo.set("")

    def add_workout_set(self):
        """Добавление подхода упражнения"""
        date = self.date_entry.get()
        exercise = self.exercises_combo.get()
        set_num = self.set_number_entry.get()
        weight = self.weight_entry.get()
        reps = self.reps_entry.get()
        notes = self.notes_entry.get()
        if not date:
            messagebox.showerror("Ошибка", "Заполните дату")
            return
        else:
            if not validate_date(date):
                messagebox.showerror("Ошибка", "Некорректная дата")
                return
            try:
                date = datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректная дата")
                return
        if not exercise:
            messagebox.showerror("Ошибка", "Выберите упражнение")
            return
        if not set_num:
            messagebox.showerror("Ошибка", "Укажите номер подхода")
            return
        else:
            try:
                set_num = int(set_num)
            except ValueError:
                messagebox.showerror("Ошибка", "Введите целочисленное значение номера подхода")
                return
            if set_num < 1:
                messagebox.showerror("Ошибка", "Номер подхода должен быть положительным")
                return
        if not weight:
            messagebox.showerror("Ошибка", "Укажите вес подхода")
            return
        else:
            try:
                weight = float(weight)
            except ValueError:
                messagebox.showerror("Ошибка", "Введите численное значение веса снаряда")
                return
            if weight <= 0:
                messagebox.showerror("Ошибка", "Вес снаряда должен быть положительным")
                return
        if not reps:
            messagebox.showerror("Ошибка", "Укажите количество повторений")
            return
        else:
            try:
                reps = int(reps)
            except ValueError:
                messagebox.showerror("Ошибка", "Введите целочисленное значение количества повторений")
                return
            if reps <= 0:
                messagebox.showerror("Ошибка", "Количество повторений должно быть положительным")
                return

        try:
            workout_set = WorkoutSet(
                date,
                exercise,
                set_num,
                weight,
                reps,
                None,
                notes
            )
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return

        try:
            ExerciseRepository.insert_workout_set(workout_set)
        except psycopg2.errors.UniqueViolation:
            messagebox.showerror("Ошибка",
                                 f"Подход {workout_set.set_num} для упражнения {workout_set.exercise_name} "
                                 "уже был добавлен на выбранную дату")
            return

        self.workout_sets = ExerciseRepository.select_workout_sets()
        self.update_tree()
        messagebox.showinfo("Готово", "Подход добавлен")

    def delete_workout_set(self):
        """Удаление выбранного в таблице подхода"""
        selected = self.tree.focus()

        if not selected:
            messagebox.showwarning("Ошибка", "Выберите строку для удаления")

            return

        workout_set_id = self.tree.item(selected, "values")[0]

        ExerciseRepository.delete_workout_set(workout_set_id)

        self.workout_sets = ExerciseRepository.select_workout_sets()
        self.update_tree()

        messagebox.showinfo("Готово", "Подход удален")

    def update_tree(self):
        """Обновляет таблицу дневника спортсмена"""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for workout_set in self.workout_sets:
            self.tree.insert("", tk.END, values=(
                workout_set.id,
                workout_set.date.strftime("%Y-%m-%d"),
                workout_set.exercise_name,
                workout_set.set_num,
                workout_set.weight,
                workout_set.reps,
                workout_set.notes
            ))

    def analyze(self):
        """Отображение графиков для раздела аналитики"""
        df = workout_sets_to_df(self.workout_sets)
        show_charts(df)
