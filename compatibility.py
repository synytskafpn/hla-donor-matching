def compare_alleles(donor_allele: str, recipient_allele: str) -> int:
    """
    Порівнює два алелі та повертає:
    2 — повний збіг;
    1 — частковий збіг;
    0 — відсутність збігу.
    """
    ...


def find_matching_alleles(donor_alleles: set, recipient_alleles: set) -> set:
    """
    Перебирає всі можливі пари алелів донора та реципієнта.
    Використовує compare_alleles().
    Повертає множину кортежів:
    (алель донора, алель реципієнта, бал збігу).
    Зберігає лише пари з балами 1 або 2.
    """
    ...


def find_all_matches(donors: dict, recipients: dict) -> dict:
    """
    Перебирає всіх донорів та реципієнтів.
    Використовує find_matching_alleles().
    Повертає словник, де:
    ключ — (ID донора, ID реципієнта);
    значення — множина підходящих пар алелів із балами.
    """
    ...
