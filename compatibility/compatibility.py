'''Обчислення HLA-схожості та побудова графа сумісності.'''

def build_compatibility(recipients, donors, weights, threshold = 50):
    """
    Вибираємо поріг сумісності в нас 50
    Перебирамо всіх реципієнтів та донорів
    Будуємо зважений дводольний граф сумісності порівнюючи кожного реципієнта з кожним донором
    Додамо лише ті ребра, вага яких не менша за встановлений поріг сумісності
    """
    inf = {}
    for r in recipients:
        inf[r['id']] = {}
        for d in donors:
            points = score(r, d, weights) # викликаємо функцію score(), яка порівнює всі
                                            #локуси двох людей та повертає відсоток схожості.
            if points >= threshold:
                inf[r['id']][d['id']] = points
    return inf

def compare_alleles(a: str, b: str) -> int:
    """
    Порівнює два нормалізовані алелі одного локусу
    2 - збіг обох числових полів та суфіксів
    1 - збіг лише першого числового поля
    0 - відсутність збігу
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
    Порівнюємо дві копії алелів донора та реципієнта.
    Викликаємо compare_alleles() для всіх можливих
    комбінацій варіантів алелів.
    Повертаємо мінімальну оцінку, щоб не завищувати
    схожість за наявності невизначеності
        """
    scores = []
    for el1 in a:
        for el2 in b:
            scores.append(compare_alleles(el1, el2))
    return min(scores)


def compare_locus(r: list[set[str]], d: list[set[str]]) -> int:
    """
    викликаємо попередню функцію таким чином порівнюємо всі можливі пари.
    """
    direct = compare_copies(r[0], d[0]) + compare_copies(r[1], d[1])
    crossed = compare_copies(r[0], d[1]) + compare_copies(r[1], d[0])
    return max(direct, crossed)


def score(recipient, donor, weights):
    """
    Обчислюмо загальний відсоток схожості одного реципієнта та одного 
    донора враховуючи всі п'ять локусів та їхні ваги
    Повертамо відсоток схожості від 0 до 100
    """
    total = 0
    for locus in weights:
        r = recipient['alleles'][locus]
        d = donor['alleles'][locus]
        points = compare_locus(r, d) # порівнюємо 2 обрані локуси
        total += points * weights[locus]
    max_score = 4 * sum(weights.values())
    return total / max_score * 100
