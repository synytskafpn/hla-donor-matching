"""
Tests for the Hungarian algorithm, Min-Cost Flow and graph_to_matrix.

Main idea: on small graphs we compare both algorithms with a brute force
that checks every possible matching, and on bigger graphs we check that
both algorithms give the same total similarity.
"""

import random

from compatibility.graph_to_matrix import graph_to_matrix
from algorithms.hungarian import hungarian_matching
from algorithms.min_cost_flow import min_cost_flow_matching

SCORES = [25.0, 37.5, 50.0, 62.5, 75.0, 87.5, 100.0]


def run_hungarian(compat, threshold):
    """
    Runs the Hungarian algorithm on a compatibility graph
    and returns (pairs as ids, total).
    """
    matrix, recipients, donors = graph_to_matrix(compat)
    if not matrix or not matrix[0]:
        return [], 0.0
    pairs, total, _ = hungarian_matching(matrix, threshold)
    # 0.0 in the matrix means "no edge", so such pairs are skipped (as in main.py)
    return [(recipients[r], donors[d]) for r, d in pairs if matrix[r][d] > 0], total


def brute_force(compat):
    """
    Best possible total similarity, found by checking every matching.
    Each recipient either gets one of its donors or stays unmatched.
    Only for tiny graphs: the number of options grows exponentially.
    """
    recipients = list(compat)

    def best_from(index, used):
        if index == len(recipients):
            return 0.0
        best = best_from(index + 1, used)  # recipient stays unmatched
        for donor, value in compat[recipients[index]].items():
            if donor not in used:
                best = max(best, value + best_from(index + 1, used | {donor}))
        return best

    return best_from(0, frozenset())


def random_graph(rng, recipients, donors, density, threshold):
    """
    Random compatibility graph with edges not lower than the threshold.
    """
    compat = {}
    for r in range(recipients):
        compat[f"R{r}"] = {}
        for d in range(donors):
            value = rng.choice(SCORES)
            if rng.random() < density and value >= threshold:
                compat[f"R{r}"][f"D{d}"] = value
    return compat


def check_valid(pairs, compat):
    """
    Each recipient and each donor appears at most once,
    and every pair is an edge of the graph.
    """
    recipients = [r for r, _ in pairs]
    donors = [d for _, d in pairs]
    assert len(recipients) == len(set(recipients))
    assert len(donors) == len(set(donors))
    for r, d in pairs:
        assert d in compat[r]


def test_graph_to_matrix():
    """
    Missing edges become 0.0, donors without edges are not included.
    """
    matrix, recipients, donors = graph_to_matrix(
        {"R1": {"D2": 70.0}, "R2": {}, "R3": {"D1": 65.0, "D2": 90.0}})
    assert recipients == ["R1", "R2", "R3"]
    assert donors == ["D2", "D1"]
    assert matrix == [[70.0, 0.0], [0.0, 0.0], [90.0, 65.0]]


def test_greedy_is_not_optimal():
    """
    Greedy choice (R1 takes its best donor D1) is worse than the optimum.
    """
    compat = {"R1": {"D1": 90.0, "D2": 80.0}, "R2": {"D1": 85.0}}
    _, hungarian_total = run_hungarian(compat, 60)
    _, flow_total, _ = min_cost_flow_matching(compat)
    assert hungarian_total == flow_total == 165.0


def test_no_edges():
    """
    Nobody passed the threshold - everyone stays unmatched.
    """
    compat = {"R1": {}, "R2": {}}
    assert run_hungarian(compat, 60) == ([], 0.0)
    assert min_cost_flow_matching(compat) == ([], 0.0, ["R1", "R2"])


def test_empty_graph():
    """
    No recipients at all.
    """
    assert min_cost_flow_matching({}) == ([], 0.0, [])
    assert hungarian_matching([], 60) == ([], 0.0, [])


def test_one_donor_many_recipients():
    """
    One donor can be used only once.
    """
    compat = {"R1": {"D1": 70.0}, "R2": {"D1": 95.0}, "R3": {"D1": 80.0}}
    pairs, total = run_hungarian(compat, 60)
    assert pairs == [("R2", "D1")] and total == 95.0
    pairs, total, unmatched = min_cost_flow_matching(compat)
    assert [(r, d) for r, d, _ in pairs] == [("R2", "D1")] and total == 95.0
    assert unmatched == ["R1", "R3"]


def test_threshold_respected():
    """
    Hungarian must ignore matrix cells below the threshold.
    """
    matrix = [[59.9, 100.0], [100.0, 10.0]]
    assert hungarian_matching(matrix, 60) == ([(0, 1), (1, 0)], 200.0, [])
    assert hungarian_matching([[59.9]], 60) == ([], 0.0, [0])


def test_against_brute_force():
    """
    On 200 small random graphs both algorithms find the optimum.
    """
    rng = random.Random(7)
    for _ in range(200):
        recipients = rng.randint(1, 6)
        donors = rng.randint(recipients, 7)
        threshold = rng.choice([0, 50, 60])
        compat = random_graph(rng, recipients, donors, 0.6, threshold)
        best = brute_force(compat)

        pairs, total = run_hungarian(compat, threshold)
        check_valid(pairs, compat)
        assert abs(total - best) < 1e-6

        flow_pairs, flow_total, _ = min_cost_flow_matching(compat)
        check_valid([(r, d) for r, d, _ in flow_pairs], compat)
        assert abs(flow_total - best) < 1e-6


def test_same_result_on_bigger_graphs():
    """
    Too big for brute force, so we only check that both algorithms agree.
    """
    rng = random.Random(42)
    for density in [0.05, 0.3, 1.0]:
        compat = random_graph(rng, 60, 90, density, 50)
        _, hungarian_total = run_hungarian(compat, 50)
        _, flow_total, _ = min_cost_flow_matching(compat)
        assert abs(hungarian_total - flow_total) < 0.01


if __name__ == "__main__":
    test_graph_to_matrix()
    test_greedy_is_not_optimal()
    test_no_edges()
    test_empty_graph()
    test_one_donor_many_recipients()
    test_threshold_respected()
    test_against_brute_force()
    test_same_result_on_bigger_graphs()
    print("All algorithm tests passed")
