"""Пошук оптимальних пар донор-реципієнт Угорським алгоритмом."""


def prepare_matrix(matrix, threshold=50.0):
    """Перетворює матрицю сумісності у матрицю штрафів."""
    rows = len(matrix)
    cols = len(matrix[0])

    max_val = 0.0
    for r in range(rows):
        for c in range(cols):
            if matrix[r][c] >= threshold and matrix[r][c] > max_val:
                max_val = matrix[r][c]

    cost_matrix = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if matrix[r][c] >= threshold:
                row.append(max_val - matrix[r][c])
            else:
                row.append(max_val)
        cost_matrix.append(row)

    return cost_matrix


def find_optimal_pairs(cost_matrix):
    """Знаходить пари з мінімальною сумою штрафів для прямокутної матриці."""
    rows = len(cost_matrix)
    cols = len(cost_matrix[0])

    u = [0.0] * (rows + 1)
    v = [0.0] * (cols + 1)
    match = [0] * (cols + 1)
    way = [0] * (cols + 1)

    for row in range(1, rows + 1):
        match[0] = row
        curr_col = 0
        min_diff = [float("inf")] * (cols + 1)
        used = [False] * (cols + 1)

        while True:
            used[curr_col] = True
            curr_row = match[curr_col]
            delta = float("inf")
            next_col = 0

            for col in range(1, cols + 1):
                if not used[col]:
                    diff = cost_matrix[curr_row - 1][col - 1] - u[curr_row] - v[col]
                    if diff < min_diff[col]:
                        min_diff[col] = diff
                        way[col] = curr_col
                    if min_diff[col] < delta:
                        delta = min_diff[col]
                        next_col = col

            for col in range(cols + 1):
                if used[col]:
                    u[match[col]] += delta
                    v[col] -= delta
                else:
                    min_diff[col] -= delta

            curr_col = next_col
            if match[curr_col] == 0:
                break

        # Пересаджуємо реципієнтів по знайденому ланцюжку
        while True:
            prev_col = way[curr_col]
            match[curr_col] = match[prev_col]
            curr_col = prev_col
            if curr_col == 0:
                break

    pairs = []
    for col in range(1, cols + 1):
        if match[col] > 0:
            pairs.append((match[col] - 1, col - 1))

    pairs.sort()
    return pairs


def hungarian_matching(matrix, threshold=50.0):
    """
    Повертає пари (реципієнт, донор), загальну вагу та реципієнтів без пари.

    >>> test = [[90.0, 75.0, 40.0], [85.0, 20.0, 30.0]]
    >>> hungarian_matching(test, 50.0)
    ([(0, 1), (1, 0)], 160.0, [])
    >>> low_test = [[40.0, 45.0], [30.0, 49.0]]
    >>> hungarian_matching(low_test, 50.0)
    ([], 0.0, [0, 1])
    """
    if not matrix or not matrix[0]:
        return [], 0.0, []

    rows = len(matrix)
    cols = len(matrix[0])
    flipped = False

    # Алгоритм працює для rows <= cols, тому при потребі перевертаємо матрицю
    if rows > cols:
        flipped = True
        work_matrix = []
        for c in range(cols):
            new_row = []
            for r in range(rows):
                new_row.append(matrix[r][c])
            work_matrix.append(new_row)
    else:
        work_matrix = matrix

    cost_matrix = prepare_matrix(work_matrix, threshold)
    raw_pairs = find_optimal_pairs(cost_matrix)

    final_pairs = []
    matched = []
    total_score = 0.0

    for pair in raw_pairs:
        if flipped:
            r = pair[1]
            c = pair[0]
        else:
            r = pair[0]
            c = pair[1]

        if matrix[r][c] >= threshold:
            final_pairs.append((r, c))
            matched.append(r)
            total_score += matrix[r][c]

    final_pairs.sort()

    unmatched = []
    for r in range(rows):
        if r not in matched:
            unmatched.append(r)

    return final_pairs, round(total_score, 2), unmatched


if __name__ == "__main__":
    import doctest
    doctest.testmod()

    test_matrix = [
        [90.0, 75.0, 40.0],
        [85.0, 20.0, 30.0]
    ]
    print("Результат:", hungarian_matching(test_matrix))
