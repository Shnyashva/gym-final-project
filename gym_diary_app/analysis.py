import pandas as pd
from matplotlib.backends._backend_tk import NavigationToolbar2Tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import tkinter as tk


def workout_sets_to_df(workout_sets: list) -> pd.DataFrame:
    """
    Преобразует список тренировочных подходов в pandas DataFrame.
    :param workout_sets: Список объектов тренировочных подходов
    :type workout_sets: list
    :return: DataFrame с данными тренировок
    """
    df = pd.DataFrame([ws.to_dict() for ws in workout_sets])
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df


def show_charts(df):
    """
    Отображает аналитические графики тренировок в отдельном окне Tkinter.

    Визуализация включает:
    1. Круговую диаграмму TOP-5 упражнений по количеству подходов
    2. Столбчатую диаграмму TOP-3 упражнений по среднему рабочему весу

    :param df: DataFrame с данными тренировок
    """
    analytics_window = tk.Toplevel()
    analytics_window.title("Аналитика тренировок")
    analytics_window.geometry("900x700")

    container = tk.Frame(analytics_window)
    container.pack(fill=tk.BOTH, expand=True)

    fig = Figure(figsize=(8, 6), dpi=100)

    ax1 = fig.add_subplot(211)
    ax2 = fig.add_subplot(212)

    # График 1
    sets_by_exercise = (
        df.groupby("exercise_name")["set_num"]
        .count()
        .sort_values(ascending=False)
        .head(5)
    )

    wedges, _ = ax1.pie(
        sets_by_exercise.values,
        startangle=90,
        radius=0.9
    )

    ax1.set_title("Распределение подходов (TOP 5)", fontsize=10)

    ax1.legend(
        wedges,
        [x for x in sets_by_exercise.index],
        title="Упражнения",
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        fontsize=7,
        title_fontsize=9
    )

    # График 2
    avg_weight = (
        df.groupby("exercise_name")["weight"]
        .mean()
        .sort_values(ascending=False)
        .head(3)
    )
    ax2.bar(
        [x for x in avg_weight.index],
        avg_weight.values
    )

    fig.tight_layout()
    ax2.set_title("Средний вес (TOP 3)", fontsize=10)
    ax2.set_ylabel("Кг", fontsize=9)
    ax2.tick_params(axis='x', labelsize=7)
    ax2.tick_params(axis='y', labelsize=9)

    fig.subplots_adjust(left=0.1, right=0.9, wspace=0.35)

    canvas = FigureCanvasTkAgg(fig, master=container)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    toolbar = NavigationToolbar2Tk(canvas, container)
    toolbar.update()
