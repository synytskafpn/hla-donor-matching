'''graph to matrix'''

def graph_to_matrix(inf: dict[str, dict[str, float]]) -> tuple[
        list[list[float]], list[str], list[str]]:
    """перетворюємо граф на матрицю ваг для реалізації угорського алгоритму"""
    recipients = list(inf)
    donors = []
    for r in inf:
        for d in inf[r]:
            if d not in donors:
                donors.append(d)
    matrix = []
    for r in recipients:
        row = []
        for d in donors:
            row.append(inf[r].get(d, 0.0))
        matrix.append(row)
    return matrix, recipients, donors
