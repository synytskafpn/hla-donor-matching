"""
Пошук оптимальних пар донор-реципієнт угорським алгоритмом.

Задача: знайти паросполучення в дводольному графі з максимальною сумою схожості.
Угорський алгоритм мінімізує суму, тому схожість перетворюємо на "штраф":
штраф = max_val - схожість. Недопустимі пари (нижче порогу) отримують
найбільший штраф max_val, а матрицю доповнюємо до квадратної фіктивними
рядками/стовпцями. Складність - O(n^3), де n = max(реципієнти, донори).
"""


def is_allowed(value, threshold):
    """
    Чи можна з'єднати пару. Схожість 0 вважаємо відсутністю ребра:
    graph_to_matrix ставить 0.0 туди, де ребра немає, і при порозі 0
    без цієї перевірки алгоритм міг би "з'єднати" непов'язаних людей.

    >>> is_allowed(65.0, 60), is_allowed(55.0, 60), is_allowed(0.0, 0)
    (True, False, False)
    """
    return value >= threshold and value > 0


def prepare_matrix(matrix, threshold=60.0):
    """Перетворює матрицю сумісності у квадратну матрицю штрафів."""
    rows = len(matrix)
    cols = len(matrix[0])
    size = max(rows, cols)

    max_val = 0.0
    for r in range(rows):
        for c in range(cols):
            if is_allowed(matrix[r][c], threshold) and matrix[r][c] > max_val:
                max_val = matrix[r][c]

    cost_matrix = []
    for r in range(size):
        new_row = []
        for c in range(size):
            if r < rows and c < cols and is_allowed(matrix[r][c], threshold):
                new_row.append(max_val - matrix[r][c])
            else:
                new_row.append(max_val)
        cost_matrix.append(new_row)

    return cost_matrix


def find_optimal_pairs(cost_matrix):
    """
    Знаходить пари з мінімальною сумою штрафів.
    u, v - потенціали рядків і стовпців, match[col] - рядок, з яким
    зараз з'єднаний стовпець col (0 означає "вільний").
    Рядки додаємо по одному і щоразу шукаємо найкоротший збільшувальний ланцюг.
    """
    size = len(cost_matrix)

    u = [0.0] * (size + 1)
    v = [0.0] * (size + 1)
    match = [0] * (size + 1)
    way = [0] * (size + 1)

    for row in range(1, size + 1):
        match[0] = row
        curr_col = 0

        min_diff = [float("inf")] * (size + 1)
        used = [False] * (size + 1)

        while True:
            used[curr_col] = True
            curr_row = match[curr_col]
            delta = float("inf")
            next_col = 0

            for col in range(1, size + 1):
                if not used[col]:
                    diff = cost_matrix[curr_row - 1][col - 1] - u[curr_row] - v[col]
                    if diff < min_diff[col]:
                        min_diff[col] = diff
                        way[col] = curr_col
                    if min_diff[col] < delta:
                        delta = min_diff[col]
                        next_col = col

            for col in range(size + 1):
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
    for col in range(1, size + 1):
        if match[col] > 0:
            pairs.append((match[col] - 1, col - 1))

    pairs.sort()
    return pairs


def hungarian_matching(matrix, threshold=60.0):
    """
    Повертає пари (реципієнт, донор), загальну вагу та реципієнтів без пари.

    >>> test = [[90.0, 75.0, 40.0], [85.0, 20.0, 30.0]]
    >>> hungarian_matching(test, 50.0)
    ([(0, 1), (1, 0)], 160.0, [])
    >>> low_test = [[40.0, 45.0], [30.0, 49.0]]
    >>> hungarian_matching(low_test, 50.0)
    ([], 0.0, [0, 1])
    """
    if len(matrix) == 0 or len(matrix[0]) == 0:
        # немає донорів - усі реципієнти залишаються без пари
        return [], 0.0, list(range(len(matrix)))

    real_rows = len(matrix)
    real_cols = len(matrix[0])
    cost_matrix = prepare_matrix(matrix, threshold)
    raw_pairs = find_optimal_pairs(cost_matrix)

    final_pairs = []
    matched = set()
    total_score = 0.0

    for pair in raw_pairs:
        r = pair[0]
        c = pair[1]
        if r < real_rows and c < real_cols and is_allowed(matrix[r][c], threshold):
            final_pairs.append((r, c))
            matched.add(r)
            total_score += matrix[r][c]

    unmatched = [r for r in range(real_rows) if r not in matched]

    return final_pairs, round(total_score, 2), unmatched


if __name__ == "__main__":
    import doctest
    doctest.testmod()
