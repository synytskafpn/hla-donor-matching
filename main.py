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

# Запуск програми через командний рядок:
# python main.py --profile general --recipients 300
#
# --profile — профіль ваг HLA-локусів
#             (general, kidney, heart, lung, stem_cells).
# --recipients — кількість реципієнтів.
# --analysis — запуск дослідження швидкодії алгоритмів.
#
# Усі параметри необов'язкові.
# За замовчуванням: general, 300 реципієнтів, без аналізу.
#
# Запуск зі стандартними параметрами:
# python main.py
#
# Запуск дослідження:
# python main.py --analysis

parser = argparse.ArgumentParser()

#Вибір профілю ваг залежно від виду трансплантації.
#Кожен профіль визначає важливість п'яти HLA-локусів.
parser.add_argument('--profile', choices=['general', 'kidney', 'heart', 'lung',
                                          'stem_cells'], default='general')

#Вибір кількості реципієнтів, решта людей із датасету стають донорами.
parser.add_argument('--recipients', type=int, default=300)

# Запуск дослідження швидкодії алгоритмів.
parser.add_argument('--analysis', action='store_true')

args = parser.parse_args()

if args.analysis:
    run_analysis()
    raise SystemExit

people = parse_data(path_0)
people = resolve_duplicates(people)
people = normalize_people(people)
validate_people(people)
recipients, donors = split_people(people, args.recipients)

weights = get_weights(args.profile)
validate_weights(weights)

inf = build_compatibility(recipients, donors, weights)
matrix, recipient_ids, donor_ids = graph_to_matrix(inf)

hungarian_pairs, hungarian_total, hungarian_unmatched = hungarian_matching(matrix)
flow_pairs, flow_total, flow_unmatched = min_cost_flow_matching(inf)

print("Hungarian:")
print("Matched pairs:", len(hungarian_pairs))
print("Total score:", hungarian_total)
print("Unmatched recipients:", len(hungarian_unmatched))

print("Min-Cost Flow:")
print("Matched pairs:", len(flow_pairs))
print("Total score:", flow_total)
print("Unmatched recipients:", len(flow_unmatched))
