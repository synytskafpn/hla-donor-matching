"""
Альтернативний жадібний алгоритм пошуку пар (реципієнт, донор).

Вхідні дані — зважений дводольний граф у форматі, який повертає
build_compatibility з compatibility/compatibility.py:

    {реципієнт: {донор: відсоток_схожості, ...}, ...}

У графі вже є лише ребра з оцінкою не нижче порогу (60%).
Реципієнти без допустимих донорів зберігаються з порожнім словником.

Ідея алгоритму:
    1. Видалити реципієнтів, у яких не залишилося донорів.
    2. Обрати реципієнта з найменшою кількістю доступних донорів
       (його найлегше залишити без пари).
    3. Призначити йому донора з найвищою оцінкою.
    4. Видалити обох з графа й повторювати, доки граф не порожній.

Рішення ніколи не переглядаються, тому ні максимальна кількість пар,
ні максимальна сумарна схожість не гарантуються. Оптимум дає
угорський алгоритм; цей алгоритм — швидкий базовий варіант для порівняння.

Складність: O(n * (n + E)), де n — кількість реципієнтів,
E — кількість ребер графа.
"""


def copy_graph(inf: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    """Створити незалежну копію графа сумісності.

    Копіюються і зовнішній, і внутрішні словники, тому зміни
    копії не впливають на оригінал.

    Args:
        inf: Реципієнти та їхні донори з оцінками.

    Returns:
        Нова копія графа.

    >>> graph = {'R1': {'D1': 80.0}}
    >>> work = copy_graph(graph)
    >>> work['R1'].pop('D1')
    80.0
    >>> graph
    {'R1': {'D1': 80.0}}
    """
    return {recipient: dict(donors) for recipient, donors in inf.items()}


def remove_empty(inf: dict[str, dict[str, float]]) -> list[str]:
    """Видалити реципієнтів, у яких немає доступних донорів.

    Граф змінюється на місці. Видалених реципієнтів уже неможливо
    поєднати з жодним донором.

    Args:
        inf: Реципієнти та їхні доступні донори з оцінками.

    Returns:
        ID видалених реципієнтів у порядку вставки в словник.

    >>> graph = {'R1': {}, 'R2': {'D1': 80.0}}
    >>> remove_empty(graph), graph
    (['R1'], {'R2': {'D1': 80.0}})
    >>> remove_empty({'R1': {'D1': 70.0}})
    []
    >>> remove_empty({})
    []
    """
    empty = [recipient for recipient, donors in inf.items() if not donors]
    for recipient in empty:
        del inf[recipient]
    return empty


def select_recipient(inf: dict[str, dict[str, float]]) -> str:
    """Обрати реципієнта з найменшою кількістю доступних донорів.
    Якщо таких кілька, обирається перший у порядку вставки.
    Args:
        inf: Непорожній граф без порожніх словників донорів.
    Returns:
        ID обраного реципієнта.
    >>> select_recipient({'R1': {'D1': 80, 'D2': 90}, 'R2': {'D1': 70}})
    'R2'
    >>> select_recipient({'R2': {'D1': 70}, 'R1': {'D2': 90}})
    'R2'
    """
    return min(inf, key=lambda recipient: len(inf[recipient]))


def select_best_donor(donors: dict[str, float]) -> str:
    """Обрати донора з найвищою оцінкою сумісності.

    Якщо оцінки однакові, обирається перший у порядку вставки.

    Args:
        donors: Непорожній словник донорів та їхніх оцінок.

    Returns:
        ID обраного донора.

    >>> select_best_donor({'D1': 60.0, 'D2': 95.0})
    'D2'
    >>> select_best_donor({'D2': 80.0, 'D1': 80.0})
    'D2'
    """
    return max(donors, key=lambda donor: donors[donor])


def assign_donor(inf: dict[str, dict[str, float]],
                 recipient: str, donor: str) -> tuple[str, str, float]:
    """Утворити пару та видалити її вершини з графа.

    Спочатку зберігається оцінка пари, потім видаляється реципієнт,
    а донор прибирається зі словників усіх інших реципієнтів.
    Граф змінюється на місці.

    Args:
        inf: Робочий граф сумісності.
        recipient: ID наявного реципієнта.
        donor: ID доступного для нього донора.

    Returns:
        Кортеж (ID реципієнта, ID донора, оцінка).

    >>> graph = {'R1': {'D1': 80.0}, 'R2': {'D1': 90.0, 'D2': 70.0}}
    >>> assign_donor(graph, 'R1', 'D1'), graph
    (('R1', 'D1', 80.0), {'R2': {'D2': 70.0}})
    >>> graph = {'R1': {'D1': 60.0}, 'R2': {'D1': 95.0}}
    >>> assign_donor(graph, 'R1', 'D1'), graph
    (('R1', 'D1', 60.0), {'R2': {}})
    """
    score = inf[recipient][donor]
    del inf[recipient]
    for donors in inf.values():
        donors.pop(donor, None)
    return recipient, donor, score


def greedy_matching(inf: dict[str, dict[str, float]]) -> tuple[
        list[tuple[str, str, float]], float, list[str]]:
    """Побудувати паросполучення за мінімальним степенем і максимальною вагою.

    Повторює кроки: видалити реципієнтів без донорів, обрати
    реципієнта з найменшою кількістю донорів і призначити йому
    найкращого донора. Попередні рішення не переглядаються.
    Вхідний граф не змінюється, тож ті самі дані можна передати
    угорському алгоритму.

    Args:
        inf: Реципієнти та сумісні з ними донори з оцінками.

    Returns:
        Кортеж із трьох елементів:
        список пар (реципієнт, донор, оцінка) у порядку призначення,
        сумарна оцінка всіх пар,
        список реципієнтів без пари в порядку їх видалення.

    >>> greedy_matching({'R1': {'D1': 80.0}, 'R2': {'D1': 95.0, 'D2': 70.0}})
    ([('R1', 'D1', 80.0), ('R2', 'D2', 70.0)], 150.0, [])
    >>> greedy_matching({'R1': {'D1': 60.0}, 'R2': {'D1': 95.0}, 'R3': {}})
    ([('R1', 'D1', 60.0)], 60.0, ['R3', 'R2'])
    >>> greedy_matching({})
    ([], 0.0, [])
    >>> greedy_matching({'R1': {}, 'R2': {}})
    ([], 0.0, ['R1', 'R2'])

    Вхідний граф залишається без змін:

    >>> graph = {'R1': {'D1': 80.0}, 'R2': {'D1': 90.0}}
    >>> _ = greedy_matching(graph)
    >>> graph
    {'R1': {'D1': 80.0}, 'R2': {'D1': 90.0}}

    Жадібний вибір не завжди оптимальний: тут R1 забирає D1,
    хоча R2 з D1 і R1 з D2 дали б більшу суму (90 + 85 = 175):

    >>> greedy_matching({'R1': {'D1': 95.0, 'D2': 85.0},
    ...                  'R2': {'D1': 90.0, 'D3': 61.0}})
    ([('R1', 'D1', 95.0), ('R2', 'D3', 61.0)], 156.0, [])
    """
    work = copy_graph(inf)
    pairs = []
    unmatched = []

    while work:
        unmatched.extend(remove_empty(work))
        if not work:
            break
        recipient = select_recipient(work)
        donor = select_best_donor(work[recipient])
        pairs.append(assign_donor(work, recipient, donor))

    total = float(sum(score for _, _, score in pairs))
    return pairs, total, unmatched


if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
