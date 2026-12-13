"""
Дослідження швидкодії: угорський алгоритм проти Min-Cost Flow.

Два експерименти:
1. Час роботи залежно від кількості реципієнтів (поріг фіксований).
2. Час роботи залежно від порогу при 300 реципієнтах. Чим нижчий поріг,
   тим більше ребер у графі сумісності, тобто граф щільніший.

Для кожного запуску перевіряємо, що обидва алгоритми дають однакову
сумарну схожість (тобто обидва знайшли оптимум).
"""

from pathlib import Path
from time import perf_counter

import matplotlib
matplotlib.use("Agg")  # зберігаємо графік у файл, вікно не відкриваємо
import matplotlib.pyplot as plt  # pylint: disable=wrong-import-position

# pylint: disable=wrong-import-position
from src.preprocessing import load_people, split_people
from src.weights import get_weights
from compatibility.compatibility import build_compatibility
from compatibility.graph_to_matrix import graph_to_matrix
from algorithms.hungarian import hungarian_matching
from algorithms.min_cost_flow import min_cost_flow_matching

RECIPIENT_COUNTS = [50, 100, 200, 300, 400, 500, 600]
THRESHOLDS = [0, 30, 40, 50, 60, 70]
FIXED_RECIPIENTS = 300
PLOT_PATH = Path(__file__).resolve().parent / "performance.png"

HUNGARIAN_COLOR = "#257de0"
FLOW_COLOR = "#f47230"


def filter_graph(compat, threshold):
    """
    Залишає в графі лише ребра з вагою не меншою за поріг.

    >>> filter_graph({"R1": {"D1": 50.0, "D2": 70.0}}, 60)
    {'R1': {'D2': 70.0}}
    """
    return {r: {d: s for d, s in donors.items() if s >= threshold}
            for r, donors in compat.items()}


def measure(compat, threshold):
    """
    Запускає обидва алгоритми на одному графі і повертає рядок результатів.
    Час угорського алгоритму включає перетворення графа на матрицю,
    бо без матриці він не працює.
    """
    start = perf_counter()
    matrix, _, _ = graph_to_matrix(compat)
    if matrix and matrix[0]:
        _, hungarian_total, _ = hungarian_matching(matrix, threshold)
    else:
        hungarian_total = 0.0
    hungarian_time = perf_counter() - start

    start = perf_counter()
    pairs, flow_total, _ = min_cost_flow_matching(compat)
    flow_time = perf_counter() - start

    return {
        "edges": sum(len(donors) for donors in compat.values()),
        "matrix_size": max(len(matrix), len(matrix[0]) if matrix else 0),
        "pairs": len(pairs),
        "hungarian_time": hungarian_time,
        "flow_time": flow_time,
        "same_result": abs(hungarian_total - flow_total) < 0.01,
    }


def by_recipients(people, weights, threshold, seed, on_step=None):
    """
    Експеримент 1: різна кількість реципієнтів, поріг фіксований.
    """
    rows = []
    for count in RECIPIENT_COUNTS:
        if count > len(people) // 2:
            break
        recipients, donors = split_people(people, count, seed)
        compat = build_compatibility(recipients, donors, weights, threshold)
        row = measure(compat, threshold)
        row["recipients"] = count
        row["threshold"] = threshold
        rows.append(row)
        if on_step:
            on_step(row)
    return rows


def by_threshold(people, weights, seed, on_step=None):
    """
    Експеримент 2: 300 реципієнтів, різні пороги (різна щільність графа).
    Повний граф будуємо один раз, а потім лише відкидаємо ребра нижче порогу.
    """
    recipients, donors = split_people(people, FIXED_RECIPIENTS, seed)
    full = build_compatibility(recipients, donors, weights, min(THRESHOLDS))
    rows = []
    for threshold in THRESHOLDS:
        row = measure(filter_graph(full, threshold), threshold)
        row["recipients"] = FIXED_RECIPIENTS
        row["threshold"] = threshold
        rows.append(row)
        if on_step:
            on_step(row)
    return rows


def draw_line(axis, x_values, y_values, color, marker, label):
    """
    Малює одну лінію і підписує її біля останньої точки.
    """
    axis.plot(x_values, y_values, color=color, linewidth=2,
              marker=marker, markersize=6, label=label)
    axis.annotate(label, (x_values[-1], y_values[-1]),
                  xytext=(6, 0), textcoords="offset points",
                  va="center", fontsize=9, color="#333333")


def save_plot(size_rows, threshold_rows, path=PLOT_PATH):
    """
    Зберігає два графіки поруч. Вісь часу логарифмічна,
    бо час відрізняється в десятки разів.
    """
    figure, (left, right) = plt.subplots(1, 2, figsize=(12, 4.5))

    x_values = [row["recipients"] for row in size_rows]
    draw_line(left, x_values, [row["hungarian_time"] for row in size_rows],
              HUNGARIAN_COLOR, "o", "Hungarian")
    draw_line(left, x_values, [row["flow_time"] for row in size_rows],
              FLOW_COLOR, "s", "Min-Cost Flow")
    left.set_title(f"Час від кількості реципієнтів (поріг {size_rows[0]['threshold']:g}%)")
    left.set_xlabel("Кількість реципієнтів")

    x_values = [row["threshold"] for row in threshold_rows]
    draw_line(right, x_values, [row["hungarian_time"] for row in threshold_rows],
              HUNGARIAN_COLOR, "o", "Hungarian")
    draw_line(right, x_values, [row["flow_time"] for row in threshold_rows],
              FLOW_COLOR, "s", "Min-Cost Flow")
    right.set_title(f"Час від порогу ({FIXED_RECIPIENTS} реципієнтів)")
    right.set_xlabel("Поріг схожості, % (нижчий поріг = більше ребер)")

    for axis in (left, right):
        axis.set_yscale("log")
        axis.set_ylabel("Час, с (логарифмічна шкала)")
        axis.grid(True, color="#e5e5e5", linewidth=0.8)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.margins(x=0.15)

    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path


def run_analysis(profile="general", threshold=60.0, seed=42, on_step=None):
    """
    Запускає обидва експерименти і зберігає графік.
    on_step - функція, яку викликаємо після кожного заміру (для виводу прогресу).
    """
    people = load_people()
    weights = get_weights(profile)
    size_rows = by_recipients(people, weights, threshold, seed, on_step)
    threshold_rows = by_threshold(people, weights, seed, on_step)
    path = save_plot(size_rows, threshold_rows)
    return size_rows, threshold_rows, path
