"""Обчислення HLA-схожості та побудова графа сумісності."""

from functools import lru_cache

DEFAULT_THRESHOLD = 60.0


def build_compatibility(recipients, donors, weights, threshold=DEFAULT_THRESHOLD):
    """
    Будує зважений дводольний граф сумісності.

    Порівнюємо кожного реципієнта з кожним донором і додаємо ребро
    лише тоді, коли відсоток схожості не менший за поріг.
    Граф зберігаємо як словник: {id реципієнта: {id донора: схожість}}.
    """
    compat = {}
    for r in recipients:
        compat[r['id']] = {}
        for d in donors:
            points = score(r, d, weights)
            if points >= threshold:
                compat[r['id']][d['id']] = points
    return compat


@lru_cache(maxsize=None)
def compare_alleles(a: str, b: str) -> int:
    """
    Порівнює два нормалізовані алелі одного локусу.
    2 - збіг обох числових полів та суфіксів
    1 - збіг лише першого числового поля
    0 - відсутність збігу

    Різних алелів у датасеті мало, а пар порівнянь мільйони,
    тому результат кешуємо через lru_cache.

    >>> compare_alleles("02:01", "02:01")
    2
    >>> compare_alleles("02:01", "02:06")
    1
    >>> compare_alleles("02:01", "03:01")
    0
    >>> compare_alleles("15", "15:01")
    1
    >>> compare_alleles("02:01N", "02:01")
    1
    """
    suffix_a = ''
    suffix_b = ''
    if a[-1].isalpha():
        suffix_a = a[-1]
        a = a[:-1]
    if b[-1].isalpha():
        suffix_b = b[-1]
        b = b[:-1]
    a = a.split(':')
    b = b.split(':')
    for el in a + b:
        if not el.isdigit():
            return 0
    if a[0] != b[0]:
        return 0
    if len(a) == 2 and len(b) == 2:
        if a[1] == b[1] and suffix_a == suffix_b:
            return 2
    return 1


def compare_copies(a: set[str], b: set[str]) -> int:
    """
    Порівнює дві алельні копії (множини можливих варіантів).
    Перебираємо всі пари варіантів і беремо мінімальну оцінку,
    щоб не завищувати схожість за невизначеності.

    >>> compare_copies({"07:01", "07:06"}, {"07:01", "07:02"})
    1
    """
    scores = []
    for el1 in a:
        for el2 in b:
            scores.append(compare_alleles(el1, el2))
    return min(scores)


def compare_locus(r: list[set[str]], d: list[set[str]]) -> int:
    """
    Порівнює один локус реципієнта і донора (по дві копії в кожного).
    Перевіряємо пряме і перехресне зіставлення копій та беремо краще,
    тому порядок запису копій не впливає на результат.

    >>> compare_locus([{"02:01"}, {"03:01"}], [{"03:01"}, {"02:06"}])
    3
    """
    direct = compare_copies(r[0], d[0]) + compare_copies(r[1], d[1])
    crossed = compare_copies(r[0], d[1]) + compare_copies(r[1], d[0])
    return max(direct, crossed)


def score(recipient, donor, weights):
    """
    Обчислює загальний відсоток схожості реципієнта і донора
    з урахуванням усіх п'яти локусів та їхніх ваг.
    Повертає число від 0 до 100.
    """
    total = 0
    for locus in weights:
        r = recipient['alleles'][locus]
        d = donor['alleles'][locus]
        total += compare_locus(r, d) * weights[locus]
    max_score = 4 * sum(weights.values())
    return total / max_score * 100
