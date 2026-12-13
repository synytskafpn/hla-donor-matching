"""
Гарний вивід у терміналі за допомогою бібліотеки rich.
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.theme import Theme

DARK_GREEN = "#0A3323"
MOSS_GREEN = "#839958"
BEIGE = "#F7F4D5"
ROSY_BROWN = "#D3968C"
MIDNIGHT_GREEN = "#105666"

console = Console(theme=Theme({"status.spinner": MOSS_GREEN}))


def score_color(score):
    """
    Повертає колір для відсотка схожості.

    >>> score_color(95.0)
    'bold #839958'
    >>> score_color(80.0)
    '#839958'
    >>> score_color(61.0)
    '#D3968C'
    """
    if score >= 90:
        return f"bold {MOSS_GREEN}"
    if score >= 75:
        return MOSS_GREEN
    return ROSY_BROWN


def make_table(title):
    """
    Створює порожню таблицю в кольорах палітри.
    """
    return Table(title=title,
                 title_style=f"bold {BEIGE}",
                 header_style=f"bold {BEIGE} on {DARK_GREEN}",
                 border_style=MIDNIGHT_GREEN)


def show_settings(args, recipient_count, donor_count):
    """
    Панель з параметрами запуску.
    """
    table = Table.grid(padding=(0, 2))
    table.add_column(style=f"bold {MOSS_GREEN}")
    table.add_column(style=BEIGE)
    table.add_row("Профіль ваг", args.profile)
    table.add_row("Поріг схожості", f"{args.threshold:g}%")
    table.add_row("Реципієнти", str(recipient_count))
    table.add_row("Донори", str(donor_count))
    table.add_row("Seed", str(args.seed))
    table.add_row("Алгоритм", args.algorithm)
    console.print(Panel(table, title=f"[bold {BEIGE}]HLA Donor Matching",
                        style=f"on {DARK_GREEN}",
                        border_style=MIDNIGHT_GREEN, expand=False))


def show_graph_info(edges, seconds):
    """
    Рядок про побудований граф сумісності.
    """
    console.print(f"[{MOSS_GREEN}]✓[/] Граф сумісності: "
                  f"[bold {BEIGE}]{edges}[/] допустимих пар за {seconds:.2f} с\n")


def show_result(result, top, recipient_count):
    """
    Таблиця пар і короткий підсумок для одного алгоритму.
    """
    pairs = result["pairs"]

    if len(pairs) == 0:
        console.print(f"[bold {BEIGE}]{result['name']}[/]: "
                      f"[{ROSY_BROWN}]жодної пари вище порогу")
    else:
        if top == 0:
            shown = pairs
        else:
            shown = pairs[:top]

        table = make_table(result["name"])
        table.add_column("#", justify="right")
        table.add_column("Реципієнт")
        table.add_column("Донор")
        table.add_column("Схожість", justify="right")

        number = 1
        for recipient, donor, score in shown:
            color = score_color(score)
            table.add_row(str(number), recipient, donor, f"[{color}]{score:.1f}%")
            number += 1

        if len(shown) < len(pairs):
            table.caption = f"показано {len(shown)} з {len(pairs)} пар; усі пари: --top 0"
        console.print(table)

    if len(pairs) > 0:
        average = result["total"] / len(pairs)
    else:
        average = 0.0
    console.print(f"Пар знайдено: [bold {BEIGE}]{len(pairs)}[/] з {recipient_count}  •  "
                  f"середня схожість: [bold {BEIGE}]{average:.1f}%[/]  •  "
                  f"час: [bold {BEIGE}]{result['seconds']:.3f} с[/]")

    unmatched = result["unmatched"]
    if len(unmatched) > 0:
        preview = ", ".join(unmatched[:5])
        if len(unmatched) > 5:
            preview += f" і ще {len(unmatched) - 5}"
        console.print(f"[bold {ROSY_BROWN}]Без донора ({len(unmatched)}):[/] {preview}")
    console.print()


def show_comparison(results):
    """
    Таблиця порівняння двох алгоритмів.
    """
    table = make_table("Порівняння алгоритмів")
    table.add_column("Алгоритм")
    table.add_column("Пар", justify="right")
    table.add_column("Сума схожості", justify="right")
    table.add_column("Час, с", justify="right")

    fastest = min(result["seconds"] for result in results)

    for result in results:
        time_text = f"{result['seconds']:.3f}"
        if result["seconds"] == fastest:
            time_text = f"[bold {MOSS_GREEN}]{time_text}"
        table.add_row(result["name"], str(len(result["pairs"])),
                      f"{result['total']:.1f}", time_text)
    console.print(table)

    difference = abs(results[0]["total"] - results[1]["total"])
    if difference < 0.01:
        console.print(f"[{MOSS_GREEN}]✓[/] Обидва алгоритми знайшли "
                      "однаково оптимальний розподіл.")
    else:
        console.print(f"[{ROSY_BROWN}]![/] Суми схожості відрізняються: "
                      "варто перевірити алгоритми.")


def show_analysis_step(row):
    """
    Рядок прогресу після кожного заміру в режимі --analysis.
    """
    mark = f"[{MOSS_GREEN}]✓[/]" if row["same_result"] else f"[{ROSY_BROWN}]![/]"
    console.print(f"{mark} {row['recipients']} реципієнтів, поріг {row['threshold']:g}%: "
                  f"Hungarian {row['hungarian_time']:.3f} с, "
                  f"Min-Cost Flow {row['flow_time']:.3f} с")


def analysis_table(title, rows):
    """
    Таблиця одного експерименту з дослідження швидкодії.
    """
    table = make_table(title)
    table.add_column("Реципієнти", justify="right")
    table.add_column("Поріг", justify="right")
    table.add_column("Ребер", justify="right")
    table.add_column("Пар", justify="right")
    table.add_column("Hungarian, с", justify="right")
    table.add_column("Flow, с", justify="right")
    table.add_column("Однаковий результат", justify="center")
    for row in rows:
        same = f"[{MOSS_GREEN}]так" if row["same_result"] else f"[{ROSY_BROWN}]ні"
        table.add_row(str(row["recipients"]), f"{row['threshold']:g}%",
                      str(row["edges"]), str(row["pairs"]),
                      f"{row['hungarian_time']:.3f}", f"{row['flow_time']:.3f}", same)
    return table


def show_analysis(size_rows, threshold_rows, plot_path):
    """
    Підсумок дослідження швидкодії: дві таблиці і шлях до графіка.
    """
    console.print()
    console.print(analysis_table("Залежність від кількості реципієнтів", size_rows))
    console.print(analysis_table("Залежність від порогу (щільності графа)", threshold_rows))
    console.print(f"Графік збережено: [bold {BEIGE}]{plot_path}[/]")
