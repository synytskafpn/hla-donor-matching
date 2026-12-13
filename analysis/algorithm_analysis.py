"""algorithm_analysis"""

from time import perf_counter
import matplotlib.pyplot as plt
from analysis.analysis_display import show_analysis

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

def run_analysis(recipient_counts):
    '''analysis'''
    people = parse_data(path_0)
    people = resolve_duplicates(people)
    people = normalize_people(people)
    validate_people(people)

    weights = get_weights()

    flow_times = []
    hungarian_times = []
    results = []

    for count in recipient_counts:
        recipients, donors = split_people(people, count)

        start = perf_counter()
        inf = build_compatibility(recipients, donors, weights)
        graph_time = perf_counter() - start

        start = perf_counter()
        matrix, _, _ = graph_to_matrix(inf)
        matrix_time = perf_counter() - start

        start = perf_counter()
        _, flow_total, _ = min_cost_flow_matching(inf)
        flow_time = perf_counter() - start

        start = perf_counter()
        _, hungarian_total, _ = hungarian_matching(matrix)
        hungarian_time = perf_counter() - start

        flow_times.append(flow_time)
        hungarian_times.append(hungarian_time)

        results.append({
            "count": count,
            "graph_time": graph_time,
            "matrix_time": matrix_time,
            "flow_time": flow_time,
            "hungarian_time": hungarian_time,
            "flow_total": flow_total,
            "hungarian_total": hungarian_total,
            "difference": abs(flow_total - hungarian_total)
        })
    show_analysis(results)

    plt.plot(recipient_counts, flow_times, marker='o', label='Min-Cost Flow')
    plt.plot(recipient_counts, hungarian_times, marker='o', label='Hungarian')

    plt.xlabel('Number of recipients')
    plt.ylabel('Execution time (s)')
    plt.title('Algorithm performance')

    plt.legend()
    plt.grid(True)
    plt.show()
