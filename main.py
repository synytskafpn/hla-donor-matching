"""hla-donor-matching main"""

import time

from cli import build_parser, check_args
from display import (
    console,
    show_settings,
    show_graph_info,
    show_result,
    show_comparison
)
from src.preprocessing import (
    path_0,
    parse_data,
    resolve_duplicates,
    normalize_people,
    validate_people,
    split_people
)
from src.weights import get_weights, validate_weights
from compatibility.compatibility import build_compatibility
from compatibility.graph_to_matrix import graph_to_matrix
from algorithms.hungarian import hungarian_matching
from algorithms.min_cost_flow import min_cost_flow_matching
from analysis.algorithm_analysis import run_analysis


def load_people():
    """
    Зчитує, очищує та нормалізує людей з датасету.
    """
    people = parse_data(path_0)
    people = resolve_duplicates(people)
    people = normalize_people(people)
    validate_people(people)
    return people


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


def run_hungarian(inf, threshold):
    """
    Запускає угорський алгоритм і переводить індекси матриці в id людей.
    """
    start = time.perf_counter()
    matrix, recipient_ids, donor_ids = graph_to_matrix(inf)
    index_pairs, _, _ = hungarian_matching(matrix, threshold)
    seconds = time.perf_counter() - start

    pairs = []
    for r, d in index_pairs:
        pairs.append((recipient_ids[r], donor_ids[d], matrix[r][d]))
    return make_result("Hungarian", pairs, list(inf), seconds)


def run_flow(inf):
    """
    Запускає Min-Cost Flow (він одразу повертає id людей).
    """
    start = time.perf_counter()
    pairs, _, _ = min_cost_flow_matching(inf)
    seconds = time.perf_counter() - start
    return make_result("Min-Cost Flow", pairs, list(inf), seconds)


def main():
    """
    Точка входу програми.
    """
    parser = build_parser()
    args = parser.parse_args()
    check_args(parser, args)

    if args.analysis:
        run_analysis()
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
        inf = build_compatibility(recipients, donors, weights, args.threshold)
        graph_seconds = time.perf_counter() - start

    edges = sum(len(donor_scores) for donor_scores in inf.values())
    show_graph_info(edges, graph_seconds)

    results = []
    if args.algorithm == "hungarian" or args.algorithm == "both":
        with console.status("Угорський алгоритм шукає пари..."):
            results.append(run_hungarian(inf, args.threshold))
    if args.algorithm == "flow" or args.algorithm == "both":
        with console.status("Min-Cost Flow шукає пари..."):
            results.append(run_flow(inf))

    for result in results:
        show_result(result, args.top, len(recipients))

    if len(results) == 2:
        show_comparison(results)


if __name__ == "__main__":
    main()
