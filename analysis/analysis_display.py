"""Оформлення результатів дослідження швидкодії."""

from display import console, make_table, MOSS_GREEN, ROSY_BROWN


def show_analysis(results):
    """
    Таблиця часу роботи алгоритмів для кожної кількості реципієнтів.
    """
    table = make_table("Дослідження швидкодії")
    table.add_column("Реципієнти", justify="right")
    table.add_column("Граф, с", justify="right")
    table.add_column("Матриця, с", justify="right")
    table.add_column("Min-Cost Flow, с", justify="right")
    table.add_column("Hungarian, с", justify="right")
    table.add_column("Різниця сум", justify="right")

    for result in results:
        flow_text = f"{result['flow_time']:.3f}"
        hungarian_text = f"{result['hungarian_time']:.3f}"

        # швидший алгоритм виділяємо зеленим
        if result["flow_time"] <= result["hungarian_time"]:
            flow_text = f"[bold {MOSS_GREEN}]{flow_text}"
        else:
            hungarian_text = f"[bold {MOSS_GREEN}]{hungarian_text}"

        table.add_row(str(result["count"]),
                      f"{result['graph_time']:.3f}",
                      f"{result['matrix_time']:.3f}",
                      flow_text,
                      hungarian_text,
                      f"{result['difference']:.2f}")
    console.print(table)

    if all(result["difference"] < 0.01 for result in results):
        console.print(f"[{MOSS_GREEN}]✓[/] В усіх запусках алгоритми знайшли "
                      "однаково оптимальний розподіл.")
    else:
        console.print(f"[{ROSY_BROWN}]![/] У деяких запусках суми схожості "
                      "відрізняються: варто перевірити алгоритми.")
