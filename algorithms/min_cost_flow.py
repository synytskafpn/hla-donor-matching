"""
Пошук оптимальних пар донор-реципієнт через потік мінімальної вартості.

Будуємо мережу: джерело -> реципієнти -> донори -> стік.
Кожне ребро має пропускну здатність 1, тому кожна людина бере участь
максимум в одній парі. Вартість ребра реципієнт -> донор дорівнює
мінус схожість, тож потік мінімальної вартості дає максимальну сумарну
схожість. Потік збільшуємо по одиниці вздовж найкоротшого шляху
(алгоритм Дейкстри з потенціалами), поки шлях ще зменшує вартість.

Головна перевага над угорським алгоритмом: працюємо лише з ребрами,
які пройшли поріг, а не з повною матрицею.
"""

import heapq

INF = float('inf')
EPS = 1e-9

# поля ребра: куди, пропускна здатність, ціна, індекс зворотного ребра
TO, CAP, COST, REV = 0, 1, 2, 3


def add_edge(graph, u, v, cost):
    """
    Додає ребро u -> v з пропускною здатністю 1
    і зворотне ребро v -> u з нульовою здатністю.
    """
    graph[u].append([v, 1, cost, len(graph[v])])
    graph[v].append([u, 0, -cost, len(graph[u]) - 1])


def build_network(compat):
    """
    Будує мережу з графа сумісності.
    Вершини: 0 - джерело, 1..n - реципієнти, n+1..n+m - донори, n+m+1 - стік.
    """
    recipients = list(compat)
    donors = []
    donor_index = {}
    for donor_scores in compat.values():
        for donor in donor_scores:
            if donor not in donor_index:
                donor_index[donor] = len(donors)
                donors.append(donor)

    n, m = len(recipients), len(donors)
    sink = n + m + 1
    graph = [[] for _ in range(n + m + 2)]

    for i, recipient in enumerate(recipients, start=1):
        add_edge(graph, 0, i, 0.0)
        for donor, weight in compat[recipient].items():
            add_edge(graph, i, n + 1 + donor_index[donor], -weight)
    for j in range(m):
        add_edge(graph, n + 1 + j, sink, 0.0)

    return graph, recipients, donors


def initial_potentials(graph, n, m):
    """
    Початкові потенціали вершин. Вартості ребер від'ємні,
    а Дейкстра працює лише з невід'ємними, тому зсуваємо
    вартості потенціалами: cost + potential[u] - potential[v] >= 0.
    """
    potential = [0.0] * (n + m + 2)
    best = [INF] * (n + m + 2)
    for r in range(1, n + 1):
        for edge in graph[r]:
            if edge[CAP] > 0:
                best[edge[TO]] = min(best[edge[TO]], edge[COST])
    for d in range(n + 1, n + m + 1):
        if best[d] < INF:
            potential[d] = best[d]
            best[n + m + 1] = min(best[n + m + 1], best[d])
    if best[n + m + 1] < INF:
        potential[n + m + 1] = best[n + m + 1]
    return potential


def dijkstra(graph, source, potential):
    """
    Алгоритм Дейкстри на залишковій мережі зі зведеними вартостями.
    Повертає відстані та попередні вершини/ребра для відновлення шляху.
    """
    size = len(graph)
    dist = [INF] * size
    prev_node = [-1] * size
    prev_edge = [-1] * size
    dist[source] = 0.0
    heap = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for i, edge in enumerate(graph[u]):
            if edge[CAP] <= 0:
                continue
            v = edge[TO]
            new_dist = d + edge[COST] + potential[u] - potential[v]
            if new_dist < dist[v] - EPS:
                dist[v] = new_dist
                prev_node[v] = u
                prev_edge[v] = i
                heapq.heappush(heap, (new_dist, v))

    return dist, prev_node, prev_edge


def augment(graph, sink, prev_node, prev_edge):
    """
    Пускає одиницю потоку вздовж знайденого шляху до стоку.
    """
    v = sink
    while prev_node[v] != -1:
        u = prev_node[v]
        edge = graph[u][prev_edge[v]]
        edge[CAP] -= 1
        graph[v][edge[REV]][CAP] += 1
        v = u


def extract_pairs(graph, recipients, donors, compat):
    """
    Зчитує пари з потоку: ребро реципієнт -> донор із нульовою
    залишковою здатністю означає, що потік по ньому пішов.
    """
    n = len(recipients)
    pairs = []
    unmatched = []
    for i, recipient in enumerate(recipients, start=1):
        matched = None
        for edge in graph[i]:
            if n < edge[TO] <= n + len(donors) and edge[CAP] == 0:
                matched = donors[edge[TO] - n - 1]
                break
        if matched is None:
            unmatched.append(recipient)
        else:
            pairs.append((recipient, matched, compat[recipient][matched]))
    return pairs, unmatched


def min_cost_flow_matching(compat):
    """
    Повертає пари (реципієнт, донор, схожість), загальну схожість
    та реципієнтів без пари.

    >>> compat = {"R1": {"D1": 90.0, "D2": 75.0}, "R2": {"D1": 85.0}}
    >>> min_cost_flow_matching(compat)
    ([('R1', 'D2', 75.0), ('R2', 'D1', 85.0)], 160.0, [])
    """
    graph, recipients, donors = build_network(compat)
    n, m = len(recipients), len(donors)
    source, sink = 0, n + m + 1
    potential = initial_potentials(graph, n, m)

    for _ in range(min(n, m)):
        dist, prev_node, prev_edge = dijkstra(graph, source, potential)
        if dist[sink] == INF:
            break
        path_cost = dist[sink] + potential[sink] - potential[source]
        if path_cost >= -EPS:
            break
        augment(graph, sink, prev_node, prev_edge)
        for v in range(len(graph)):
            if dist[v] < INF:
                potential[v] += dist[v]

    pairs, unmatched = extract_pairs(graph, recipients, donors, compat)
    total = float(sum(score for _, _, score in pairs))
    return pairs, total, unmatched


if __name__ == "__main__":
    import doctest
    doctest.testmod()
