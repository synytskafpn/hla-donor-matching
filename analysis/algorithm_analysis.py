"""algorithm_analysis"""

from time import perf_counter
import matplotlib.pyplot as plt

from src.preprocessing import (
    path_0,
    parse_data,
    resolve_duplicates,
    normalize_people,
    validate_people,
    split_people
)
from src.weights import get_weights
from compatibility.compatibility import build_compatibility
from compatibility.graph_to_matrix import graph_to_matrix
from algorithms.min_cost_flow import min_cost_flow_matching
from algorithms.hungarian import hungarian_matching

def run_analysis():
    '''analysis'''
    people = parse_data(path_0)
    people = resolve_duplicates(people)
    people = normalize_people(people)
    validate_people(people)

    weights = get_weights()

    # recipient_counts = [10, 50, 100, 200, 300, 400, 500, 600]
    recipient_counts = [10, 50]
    graph_times = []
    matrix_times = []
    flow_times = []
    hungarian_times = []

    for count in recipient_counts:
        recipients, donors = split_people(people, count)

        start = perf_counter()
        inf = build_compatibility(recipients, donors, weights)
        graph_time = perf_counter() - start

        print(f"Graph construction time for {count} recipients:", graph_time)

        start = perf_counter()
        matrix, _, _ = graph_to_matrix(inf)
        matrix_time = perf_counter() - start

        print(f"Matrix construction time for {count} recipients:", matrix_time)

        start = perf_counter()
        _, flow_total, _ = min_cost_flow_matching(inf)
        flow_time = perf_counter() - start

        print(f"Min-Cost Flow time for {count} recipients:", flow_time)

        start = perf_counter()
        _, hungarian_total, _ = hungarian_matching(matrix)
        hungarian_time = perf_counter() - start

        print(f"Hungarian time for {count} recipients:", hungarian_time)

        graph_times.append(graph_time)
        matrix_times.append(matrix_time)
        flow_times.append(flow_time)
        hungarian_times.append(hungarian_time)

        print()

        print("Min-Cost Flow total score:", flow_total)
        print("Hungarian total score:", hungarian_total)
        print("Score difference:", abs(flow_total - hungarian_total))

        print()
        print()

    plt.plot(recipient_counts, flow_times, marker='o', label='Min-Cost Flow')
    plt.plot(recipient_counts, hungarian_times, marker='o', label='Hungarian')

    plt.xlabel('Number of recipients')
    plt.ylabel('Execution time (s)')
    plt.title('Algorithm performance')

    plt.legend()
    plt.grid(True)
    plt.show()
