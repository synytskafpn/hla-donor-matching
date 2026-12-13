"""hla-donor-matching main"""

from time import perf_counter

from cli import build_parser, check_args, check_recipient_limit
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
from compatibility.graph_display import show_graph
from algorithms.hungarian import hungarian_matching
from algorithms.min_cost_flow import min_cost_flow_matching
from analysis.algorithm_analysis import run_analysis

# Запуск програми через командний рядок:
#
# --profile — профіль ваг HLA-локусів
#             (general, kidney, heart, lung, stem_cells).
# --recipients — кількість реципієнтів.
# --threshold — мінімальний поріг схожості у відсотках (0-100).
# --algorithm — вибір алгоритму (hungarian, flow, both).
# --seed — параметр випадкового розподілу людей.
# --top — кількість пар для виведення (0 — усі пари).
# --analysis — запуск дослідження швидкодії алгоритмів.
#
# Усі параметри необов'язкові.
# За замовчуванням: general, 300 реципієнтів, поріг 50%,
# обидва алгоритми, seed 42, виведення 10 пар, без аналізу.
#
# Запуск зі стандартними параметрами:
# python main.py
#
# Запуск з візуалізацією результатів одного алгоритму:
# python main.py --algorithm flow --visualize 3
#
# Запуск з візуалізацією графа:
# python main.py --visualize 3
#
# Запуск дослідження:
# python main.py --analysis
#
# --counts — список кількостей реципієнтів для дослідження.
# За замовчуванням: 10, 50.
#
# Запуск дослідження з власними параметрами:
# python main.py --analysis --counts 10 50 100 200 300

parser = build_parser()
args = parser.parse_args()
check_args(parser, args)

people = parse_data(path_0)
people = resolve_duplicates(people)
people = normalize_people(people)
validate_people(people)
check_recipient_limit(parser, args, len(people))

if args.analysis:
    run_analysis(args.counts)
    raise SystemExit

recipients, donors = split_people(people, args.recipients, args.seed)
weights = get_weights(args.profile)
validate_weights(weights)
show_settings(args, len(recipients), len(donors))

start = perf_counter()
with console.status("Будуємо граф сумісності..."):
    inf = build_compatibility(recipients, donors, weights, args.threshold)
graph_time = perf_counter() - start

edge_count = sum(len(d) for d in inf.values())
show_graph_info(edge_count, graph_time)

results = []

if args.algorithm in ('hungarian', 'both'):
    matrix, recipient_ids, donor_ids = graph_to_matrix(inf)

    start = perf_counter()
    hungarian_pairs, hungarian_total, _ = hungarian_matching(matrix, args.threshold)
    hungarian_time = perf_counter() - start

    pairs = []
    for r, d in hungarian_pairs:
        pairs.append((recipient_ids[r], donor_ids[d], matrix[r][d]))

    matched_ids = {r for r, _, _ in pairs}
    unmatched = [r for r in recipient_ids if r not in matched_ids]

    results.append({
        "name": "Hungarian",
        "pairs": pairs,
        "total": hungarian_total,
        "unmatched": unmatched,
        "seconds": hungarian_time
    })

if args.algorithm in ('flow', 'both'):
    start = perf_counter()
    flow_pairs, flow_total, flow_unmatched = min_cost_flow_matching(inf)
    flow_time = perf_counter() - start

    results.append({
        "name": "Min-Cost Flow",
        "pairs": flow_pairs,
        "total": flow_total,
        "unmatched": flow_unmatched,
        "seconds": flow_time
    })

for result in results:
    show_result(result, args.top, len(recipients))
if len(results) == 2:
    show_comparison(results)

if args.visualize > 0:
    for result in results:
        show_graph(inf, result["pairs"], args.visualize, result["name"])
