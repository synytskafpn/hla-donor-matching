"""Перетворення графа сумісності на матрицю для угорського алгоритму."""


def graph_to_matrix(compat: dict[str, dict[str, float]]) -> tuple[
        list[list[float]], list[str], list[str]]:
    """
    Перетворює граф сумісності на матрицю ваг.
    Рядки - реципієнти, стовпці - донори, які мають хоча б одне ребро.
    Якщо ребра немає, у клітинці стоїть 0.0.

    >>> graph_to_matrix({"R1": {"D1": 80.0}, "R2": {"D2": 65.0, "D1": 70.0}})
    ([[80.0, 0.0], [70.0, 65.0]], ['R1', 'R2'], ['D1', 'D2'])
    """
    recipients = list(compat)
    donors = []
    seen = set()  # пошук у множині O(1), у списку був би O(n)
    for r in compat:
        for d in compat[r]:
            if d not in seen:
                seen.add(d)
                donors.append(d)
    matrix = []
    for r in recipients:
        row = []
        for d in donors:
            row.append(compat[r].get(d, 0.0))
        matrix.append(row)
    return matrix, recipients, donors
