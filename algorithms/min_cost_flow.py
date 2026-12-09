"""
Паросполучення максимальної ваги через потік мінімальної вартості.

Вхідні дані — зважений дводольний граф у форматі, який повертає
build_compatibility з compatibility/compatibility.py:

    {реципієнт: {донор: відсоток_схожості, ...}, ...}

Ідея алгоритму:
    1. Побудувати мережу: джерело S -> реципієнти -> донори -> стік T.
       Усі ребра мають пропускну здатність 1. Ребро R -> D має
       вартість -вага, тому мінімальна вартість = максимальна сума ваг.
    2. Для кожного ребра зберігається зворотне ребро з протилежною
       вартістю. Прохід ним означає «забрати донора назад», тобто
       алгоритм може переглядати попередні рішення.
    3. Поки існує шлях S -> T з від'ємною вартістю, знайти найдешевший
       такий шлях і пустити ним одиницю потоку (одна нова пара).
    4. Зупинитися, коли найдешевший шлях має вартість >= 0:
       нова пара вже не збільшить суму ваг.

Щоб Дейкстра працював із від'ємними вартостями, використовуються
потенціали вершин: зведена вартість c(u, v) + phi(u) - phi(v) >= 0.

Результат точний — така сама сума, як в угорського алгоритму.
Складність: O(n * E * log V), де n — кількість реципієнтів,
E — кількість ребер, V — кількість вершин мережі.
"""

import heapq

INF = float('inf')
EPS = 1e-9

# Індекси полів ребра: [куди, залишкова_пропускна_здатність, вартість, індекс_зворотного]
TO, CAP, COST, REV = 0, 1, 2, 3


def add_edge(graph: list[list[list]], u: int, v: int, cost: float) -> None:
    """Додати ребро u -> v з пропускною здатністю 1 та зворотне ребро v -> u.

    Зворотне ребро має пропускну здатність 0 і вартість -cost.
    Кожне ребро зберігає індекс свого «партнера» у списку іншої вершини.

    Args:
        graph: Списки суміжності мережі.
        u: Початкова вершина.
        v: Кінцева вершина.
        cost: Вартість проходу ребром.

    >>> g = [[], []]
    >>> add_edge(g, 0, 1, -80.0)
    >>> g
    [[[1, 1, -80.0, 0]], [[0, 0, 80.0, 0]]]
    """
    graph[u].append([v, 1, cost, len(graph[v])])
    graph[v].append([u, 0, -cost, len(graph[u]) - 1])


def build_network(inf: dict[str, dict[str, float]]) -> tuple[
        list[list[list]], list[str], list[str]]:
    """Побудувати потокову мережу з графа сумісності.

    Нумерація вершин: 0 — джерело S, 1..n — реципієнти,
    n+1..n+m — донори, n+m+1 — стік T.

    Args:
        inf: Реципієнти та сумісні з ними донори з оцінками.

    Returns:
        Кортеж (мережа, список реципієнтів, список донорів).
        Порядок реципієнтів і донорів — порядок першої появи у вхідних даних.

    >>> g, rs, ds = build_network({'R1': {'D1': 80.0}, 'R2': {}})
    >>> rs, ds, len(g)
    (['R1', 'R2'], ['D1'], 5)
    >>> [edge[TO] for edge in g[0]]
    [1, 2]
    >>> g[1][1]
    [3, 1, -80.0, 0]
    """
    recipients = list(inf)
    donors = []
    donor_index = {}
    for donor_scores in inf.values():
        for donor in donor_scores:
            if donor not in donor_index:
                donor_index[donor] = len(donors)
                donors.append(donor)

    n, m = len(recipients), len(donors)
    sink = n + m + 1
    graph = [[] for _ in range(n + m + 2)]

    for i, recipient in enumerate(recipients, start=1):
        add_edge(graph, 0, i, 0.0)
        for donor, weight in inf[recipient].items():
            add_edge(graph, i, n + 1 + donor_index[donor], -weight)
    for j in range(m):
        add_edge(graph, n + 1 + j, sink, 0.0)

    return graph, recipients, donors


def initial_potentials(graph: list[list[list]], n: int, m: int) -> list[float]:
    """Обчислити початкові потенціали — найкоротші відстані від S.

    Мережа до першого кроку не має циклів і складається з шарів
    S -> R -> D -> T, тому відстані рахуються пошарово без Беллмана-Форда.
    Недосяжні вершини отримують 0: Дейкстра їх однаково не відвідає.

    Args:
        graph: Потокова мережа без потоку.
        n: Кількість реципієнтів.
        m: Кількість донорів.

    Returns:
        Список потенціалів для всіх вершин.

    >>> g, _, _ = build_network({'R1': {'D1': 80.0, 'D2': 70.0},
    ...                          'R2': {'D1': 90.0}})
    >>> initial_potentials(g, 2, 2)
    [0.0, 0.0, 0.0, -90.0, -70.0, -90.0]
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


def dijkstra(graph: list[list[list]], source: int,
             potential: list[float]) -> tuple[list[float], list[int], list[int]]:
    """Знайти найкоротші шляхи від source за зведеними вартостями.

    Розглядаються лише ребра із залишковою пропускною здатністю.
    Зведена вартість c(u, v) + phi(u) - phi(v) невід'ємна,
    тому звичайний Дейкстра дає правильний результат.

    Args:
        graph: Залишкова мережа.
        source: Початкова вершина.
        potential: Потенціали вершин.

    Returns:
        Кортеж (відстані, попередня вершина, індекс ребра в попередній вершині).
        Для недосяжних вершин відстань дорівнює INF, а попередня вершина -1.

    >>> g = [[], [], []]
    >>> add_edge(g, 0, 1, 2.0); add_edge(g, 1, 2, 3.0); add_edge(g, 0, 2, 9.0)
    >>> dist, prev, _ = dijkstra(g, 0, [0.0, 0.0, 0.0])
    >>> dist, prev
    ([0.0, 2.0, 5.0], [-1, 0, 1])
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


def augment(graph: list[list[list]], sink: int,
            prev_node: list[int], prev_edge: list[int]) -> None:
    """Пустити одиницю потоку вздовж знайденого шляху до sink.

    Кожне ребро шляху втрачає 1 пропускної здатності,
    а його зворотне ребро отримує 1.

    Args:
        graph: Залишкова мережа (змінюється на місці).
        sink: Кінцева вершина шляху.
        prev_node: Попередні вершини з dijkstra.
        prev_edge: Індекси ребер з dijkstra.

    >>> g = [[], [], []]
    >>> add_edge(g, 0, 1, 0.0); add_edge(g, 1, 2, -5.0)
    >>> _, prev, edges = dijkstra(g, 0, [0.0, 0.0, -5.0])
    >>> augment(g, 2, prev, edges)
    >>> g[1][1][CAP], g[2][0][CAP]
    (0, 1)
    """
    v = sink
    while prev_node[v] != -1:
        u = prev_node[v]
        edge = graph[u][prev_edge[v]]
        edge[CAP] -= 1
        graph[v][edge[REV]][CAP] += 1
        v = u


def extract_pairs(graph: list[list[list]], recipients: list[str],
                  donors: list[str], inf: dict[str, dict[str, float]]) -> tuple[
                      list[tuple[str, str, float]], list[str]]:
    """Прочитати пари з мережі після завершення алгоритму.

    Пара (R, D) існує, якщо прямим ребром R -> D пройшов потік,
    тобто його залишкова пропускна здатність дорівнює 0.

    Args:
        graph: Мережа з потоком.
        recipients: Реципієнти в порядку нумерації.
        donors: Донори в порядку нумерації.
        inf: Вхідний граф (для точних значень ваг).

    Returns:
        Кортеж (пари у порядку реципієнтів, реципієнти без пари).

    >>> g, rs, ds = build_network({'R1': {'D1': 80.0}, 'R2': {}})
    >>> g[1][1][CAP] = 0
    >>> extract_pairs(g, rs, ds, {'R1': {'D1': 80.0}, 'R2': {}})
    ([('R1', 'D1', 80.0)], ['R2'])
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
            pairs.append((recipient, matched, inf[recipient][matched]))
    return pairs, unmatched


def min_cost_flow_matching(inf: dict[str, dict[str, float]]) -> tuple[
        list[tuple[str, str, float]], float, list[str]]:
    """Знайти паросполучення максимальної ваги через потік мінімальної вартості.

    Послідовно додає найдешевші шляхи S -> T, доки вони збільшують
    сумарну вагу. Вхідний граф не змінюється.

    Args:
        inf: Реципієнти та сумісні з ними донори з оцінками.

    Returns:
        Кортеж із трьох елементів:
        список пар (реципієнт, донор, оцінка) у порядку реципієнтів,
        сумарна оцінка всіх пар,
        список реципієнтів без пари.

    Приклад, де жадібний алгоритм дає 156, а оптимум — 175
    (R1 «переходить» на D2, щоб R2 отримав D1):

    >>> min_cost_flow_matching({'R1': {'D1': 95.0, 'D2': 85.0},
    ...                         'R2': {'D1': 90.0, 'D3': 61.0}})
    ([('R1', 'D2', 85.0), ('R2', 'D1', 90.0)], 175.0, [])
    >>> min_cost_flow_matching({'R1': {'D1': 80.0}, 'R2': {'D1': 95.0, 'D2': 70.0}})
    ([('R1', 'D1', 80.0), ('R2', 'D2', 70.0)], 150.0, [])
    >>> min_cost_flow_matching({'R1': {'D1': 60.0}, 'R2': {'D1': 95.0}, 'R3': {}})
    ([('R2', 'D1', 95.0)], 95.0, ['R1', 'R3'])

    Крайні випадки:

    >>> min_cost_flow_matching({})
    ([], 0.0, [])
    >>> min_cost_flow_matching({'R1': {}, 'R2': {}})
    ([], 0.0, ['R1', 'R2'])

    Вхідний граф залишається без змін:

    >>> graph = {'R1': {'D1': 80.0}, 'R2': {'D1': 90.0}}
    >>> _ = min_cost_flow_matching(graph)
    >>> graph
    {'R1': {'D1': 80.0}, 'R2': {'D1': 90.0}}
    """
    graph, recipients, donors = build_network(inf)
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

    pairs, unmatched = extract_pairs(graph, recipients, donors, inf)
    total = float(sum(score for _, _, score in pairs))
    return pairs, total, unmatched


if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
