'''compatibility'''

import json
from src.preprocessing import path, parse_data, resolve_duplicates, \
    normalize_people, validate_people, split_people
from src.weights import get_weights, validate_weights

def compare_alleles(a: str, b: str) -> int:
    """
    Compare two normalized alleles from the same HLA locus.
    Args:
        a: An allele of the recipient, for example '02:01'.
        b: An allele of the donor, for example '02:06'.
    Returns:
        2 if both numeric fields and suffixes match, 1 if only the
        first numeric field matches, or 0 if the first fields differ.
        Alleles with only one numeric field can receive at most 1 point.
        Invalid numeric fields receive 0 points.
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
    Compare two allele copies that may contain multiple possible variants.
    Args:
        a: A nonempty set of possible variants for one recipient allele copy.
        b: A nonempty set of possible variants for one donor allele copy.
    Returns:
        The minimum score (0, 1 or 2) among all pairs of variants.
        The minimum is used to account for uncertainty conservatively.
    """
    scores = []
    for el1 in a:
        for el2 in b:
            scores.append(compare_alleles(el1, el2))
    return min(scores)

def compare_locus(r: list[set[str]], d: list[set[str]]) -> int:
    """
    Compare both allele copies of a recipient and a donor at one HLA locus.
    Args:
        r: A list of two sets representing the recipient's allele copies.
        d: A list of two sets representing the donor's allele copies.
    Returns:
        An integer from 0 to 4: the greater of the direct and crossed
        pairing scores. Each allele copy is used exactly once in a pairing.
    """
    direct = compare_copies(r[0], d[0]) + compare_copies(r[1], d[1])
    crossed = compare_copies(r[0], d[1]) + compare_copies(r[1], d[0])
    return max(direct, crossed)

def score(recipient: dict, donor: dict, weights: dict[str, int | float]) -> float:
    """
    Calculate the weighted HLA similarity of one recipient and one donor.
    Args:
        recipient: A preprocessed person dictionary containing id and alleles.
        donor: A preprocessed person dictionary containing id and alleles.
        weights: A validated dictionary mapping each of the five HLA loci
            to its nonnegative weight, with at least one positive weight.
    Returns:
        A similarity percentage from 0 to 100. Each locus score is multiplied
        by its weight, and the total is divided by the maximum possible
        weighted score and multiplied by 100. This is a mathematical model,
        not a clinical compatibility assessment.
    """
    total = 0
    for locus in weights:
        r = recipient['alleles'][locus]
        d = donor['alleles'][locus]
        total += compare_locus(r, d) * weights[locus]
    return total / (4 * sum(weights.values())) * 100

def build_compatibility(recipients: list[dict], donors: list[dict], weights: \
                        dict[str, int | float]) -> dict[str, dict[str, float]]:
    """
    Build a weighted bipartite graph by comparing every recipient with every donor.
    Args:
        recipients: A list of preprocessed recipient dictionaries.
        donors: A list of preprocessed donor dictionaries.
        weights: A validated dictionary of weights for the five HLA loci.
    Returns:
        A nested dictionary in which each recipient ID maps to a dictionary
        of donor IDs and their similarity percentages. Only scores of at least
        60 percent are included. Recipients without eligible donors are kept
        with an empty dictionary. The function does not assign donors.
    """
    inf = {}
    for r in recipients:
        inf[r['id']] = {}
        for d in donors:
            points = score(r, d, weights)
            if points >= 60:
                inf[r['id']][d['id']] = points
    return inf

def main() -> None:
    """Prepare data, calculate compatibility and save the results to a JSON file."""
    people = parse_data(path)
    people = resolve_duplicates(people)
    people = normalize_people(people)
    validate_people(people)
    recipients, donors = split_people(people, 300, 42)
    weights = get_weights('general')
    validate_weights(weights)
    inf = build_compatibility(recipients, donors, weights)
    with open('compatibility.json', 'w', encoding='utf-8') as file:
        json.dump(inf, file, indent=4)
    print('Saved: compatibility.json')

if __name__ == '__main__':
    main()
