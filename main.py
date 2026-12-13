"""hla-donor-matching main"""

import csv
import time

from cli import build_parser, check_args
from display import (
    console,
    show_settings,
    show_graph_info,
    show_result,
    show_comparison,
    show_analysis_step,
    show_analysis
)
from src.preprocessing import load_people, split_people
from src.weights import get_weights, validate_weights
from compatibility.compatibility import build_compatibility
from compatibility.graph_to_matrix import graph_to_matrix
from algorithms.hungarian import hungarian_matching
from algorithms.min_cost_flow import min_cost_flow_matching
from analysis.algorithm_analysis import run_analysis


def make_result(name, pairs, recipient_ids, seconds):
    """
    Збирає результат будь-якого алгоритму в однаковий словник.
    pairs — список (id реципієнта, id донора, відсоток схожості).

    >>> result = make_result("Test", [("R1", "D1", 75.0)], ["R1", "R2"], 0.5)
    >>> result["total"], result["unmatched"]
    (75.0, ['R2'])
    """
    pairs = sorted(pairs, key=lambda pair: pair[2], reverse=True)
    matched = {recipient for recipient, _, _ in pairs}
    return {
        "name": name,
        "pairs": pairs,
        "total": sum(score for _, _, score in pairs),
        "unmatched": [r for r in recipient_ids if r not in matched],
        "seconds": seconds,
    }


def run_hungarian(compat, threshold):
    """
    Запускає угорський алгоритм і переводить індекси матриці в id людей.
    """
    start = time.perf_counter()
    matrix, recipient_ids, donor_ids = graph_to_matrix(compat)
    index_pairs = []
    if matrix and matrix[0]:
        index_pairs, _, _ = hungarian_matching(matrix, threshold)
    seconds = time.perf_counter() - start

    pairs = []
    for r, d in index_pairs:
        pairs.append((recipient_ids[r], donor_ids[d], matrix[r][d]))
    return make_result("Hungarian", pairs, list(compat), seconds)


def run_flow(compat):
    """
    Запускає Min-Cost Flow (він одразу повертає id людей).
    """
    start = time.perf_counter()
    pairs, _, _ = min_cost_flow_matching(compat)
    seconds = time.perf_counter() - start
    return make_result("Min-Cost Flow", pairs, list(compat), seconds)


def save_pairs(results, path):
    """
    Записує пари всіх запущених алгоритмів у CSV-файл.
    """
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["algorithm", "recipient", "donor", "similarity"])
        for result in results:
            for recipient, donor, score in result["pairs"]:
                writer.writerow([result["name"], recipient, donor, f"{score:.2f}"])


def analysis_mode(args):
    """
    Режим дослідження швидкодії (--analysis).
    """
    with console.status("Дослідження швидкодії, це займе кілька хвилин..."):
        size_rows, threshold_rows, plot_path = run_analysis(
            args.profile, args.threshold, args.seed, on_step=show_analysis_step)
    show_analysis(size_rows, threshold_rows, plot_path)


def main():
    """
    Точка входу програми.
    """
    parser = build_parser()
    args = parser.parse_args()
    check_args(parser, args)

    if args.analysis:
        analysis_mode(args)
        return

    with console.status("Зчитування та підготовка даних..."):
        people = load_people()

    max_recipients = len(people) // 2
    if args.recipients > max_recipients:
        parser.error(f"--recipients: у датасеті {len(people)} людей, "
                     f"тож реципієнтів може бути максимум {max_recipients}")

    recipients, donors = split_people(people, args.recipients, args.seed)
    weights = get_weights(args.profile)
    validate_weights(weights)

    show_settings(args, len(recipients), len(donors))

    with console.status("Обчислення HLA-схожості для всіх пар..."):
        start = time.perf_counter()
        compat = build_compatibility(recipients, donors, weights, args.threshold)
        graph_seconds = time.perf_counter() - start

    edges = sum(len(donor_scores) for donor_scores in compat.values())
    show_graph_info(edges, graph_seconds)

    results = []
    if args.algorithm in ("hungarian", "both"):
        with console.status("Угорський алгоритм шукає пари..."):
            results.append(run_hungarian(compat, args.threshold))
    if args.algorithm in ("flow", "both"):
        with console.status("Min-Cost Flow шукає пари..."):
            results.append(run_flow(compat))

    for result in results:
        show_result(result, args.top, len(recipients))

    if len(results) == 2:
        show_comparison(results)

    if args.output:
        save_pairs(results, args.output)
        console.print(f"\nПари збережено у файл [bold]{args.output}[/]")


if __name__ == "__main__":
    main()
