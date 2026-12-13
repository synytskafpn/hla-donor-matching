import heapq

INF = float('inf')
EPS = 1e-9

#куди,пропускна здатність, ціна, індекс зворотного
TO, CAP, COST, REV = 0, 1, 2, 3


def add_edge(graph, u, v, cost):
    graph[u].append([v, 1, cost, len(graph[v])])
    graph[v].append([u, 0, -cost, len(graph[u]) - 1])

def build_network(inf):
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


def initial_potentials(graph, n, m):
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
    v = sink
    while prev_node[v] != -1:
        u = prev_node[v]
        edge = graph[u][prev_edge[v]]
        edge[CAP] -= 1
        graph[v][edge[REV]][CAP] += 1
        v = u


def extract_pairs(graph, recipients, donors, inf):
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


def min_cost_flow_matching(inf):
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
