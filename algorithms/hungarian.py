"""Пошук оптимальних пар донор-реципієнт Угорським алгоритмом."""

def prepare_matrix(matrix):
    """Перетворює матрицю сумісності у квадратну матрицю штрафів."""
    rows= len(matrix)
    cols=len(matrix[0])
    max_val=0.0
    for r in range(rows):
        for c in range(cols):
            if matrix[r][c]>max_val:
                max_val = matrix[r][c]

    cost_matrix=[]
    for r in range(rows):
        new_row=[]
        for c in range(cols):
            new_row.append(max_val-matrix[r][c])
        cost_matrix.append(new_row)

    while len(cost_matrix)<cols:
        dummy_row=[]
        for _ in range(cols):
            dummy_row.append(0.0)
        cost_matrix.append(dummy_row)
    return cost_matrix


def reduce_matrix(cost_matrix):
    """Віднімає мінімальні елементи по рядках і стовпцях."""
    size = len(cost_matrix)

    for r in range(size):
        min_in_row=min(cost_matrix[r])
        for c in range(size):
            cost_matrix[r][c]=round(cost_matrix[r][c]-min_in_row,6)

    for c in range(size):
        col_values=[]
        for r in range(size):
            col_values.append(cost_matrix[r][c])
        min_in_col = min(col_values)
        for r in range(size):
            cost_matrix[r][c] = round(cost_matrix[r][c]-min_in_col, 6)


def find_zero_matching(cost_matrix):
    """Підбирає максимальну кількість незалежних пар по нулях."""
    size=len(cost_matrix)
    used_rows=[]
    used_cols=[]
    pairs=[]

    while True:
        best_row= -1
        min_zeros = (size+1)
        for r in range(size):
            if r in used_rows:
                continue

            zeros_count = 0
            for c in range(size):
                if c not in used_cols and cost_matrix[r][c] == 0:
                    zeros_count += 1

            if 0 < zeros_count < min_zeros:
                min_zeros =zeros_count
                best_row=r

        if best_row==(-1):
            break

        for c in range(size):
            if c not in used_cols and cost_matrix[best_row][c]==0:
                pairs.append((best_row, c))
                used_rows.append(best_row)
                used_cols.append(c)
                break

    pairs.sort()
    return pairs


def create_new_zeros(cost_matrix, pairs):
    """Закреслює нулі лініями та оновлює матрицю для появи нових нулів."""
    size= len(cost_matrix)
    matched_rows = []
    for r, _ in pairs:
        matched_rows.append(r)

    marked_rows=[]
    for r in range(size):
        if r not in matched_rows:
            marked_rows.append(r)

    marked_cols=[]
    while True:
        added_new = False
        for r in marked_rows:
            for c in range(size):
                if cost_matrix[r][c]==0 and c not in marked_cols:
                    marked_cols.append(c)
                    added_new = True

        for r, c in pairs:
            if c in marked_cols and r not in marked_rows:
                marked_rows.append(r)
                added_new = True

        if not added_new:
            break

    covered_rows=[]
    for r in range(size):
        if r not in marked_rows:
            covered_rows.append(r)
    covered_cols=marked_cols
    min_open=float("inf")
    for r in range(size):
        for c in range(size):
            if r not in covered_rows and c not in covered_cols:
                if cost_matrix[r][c] < min_open:
                    min_open=cost_matrix[r][c]

    for r in range(size):
        for c in range(size):
            if r not in covered_rows and c not in covered_cols:
                cost_matrix[r][c]=round(cost_matrix[r][c]-min_open, 6)
            elif r in covered_rows and c in covered_cols:
                cost_matrix[r][c]=round(cost_matrix[r][c]+min_open, 6)


def hungarian_matching(matrix, threshold=60.0):
    """
    Повертає оптимальні пари (реципієнт, донор) із сумісністю >= threshold.

    >>> test=[[90.0, 75.0, 40.0], [85.0, 20.0, 30.0]]
    >>> hungarian_matching(test, 60.0)
    [(0, 1), (1, 0)]
    >>> low_test=[[40.0, 50.0], [30.0, 55.0]]
    >>> hungarian_matching(low_test, 60.0)
    []
    """
    if not matrix or not matrix[0]:
        return []

    real_rows=len(matrix)
    cost_matrix=prepare_matrix(matrix)
    size=len(cost_matrix)
    reduce_matrix(cost_matrix)
    while True:
        pairs = find_zero_matching(cost_matrix)
        if len(pairs)==size:
            break
        create_new_zeros(cost_matrix, pairs)

    final_pairs =[]
    for r, c in pairs:
        if r<real_rows and matrix[r][c]>=threshold:
            final_pairs.append((r,c))
    return final_pairs


if __name__ == "__main__":
    import doctest
    doctest.testmod()

    test_matrix = [
        [90.0, 75.0, 40.0],
        [85.0, 20.0, 30.0]]
    print("Результат:", hungarian_matching(test_matrix, threshold=60.0))
