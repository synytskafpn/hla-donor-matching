"""
Tests for HLA similarity scoring and the compatibility graph.
"""

from compatibility.compatibility import (
    compare_alleles,
    compare_copies,
    compare_locus,
    score,
    build_compatibility
)
from src.weights import get_weights


def make_person(person_id, alleles):
    """
    Creates a person in the normalized format.
    alleles - dict {locus: (copy1, copy2)}, each copy is a string like "02:01"
    or "07:01/07:06" for ambiguous records.
    """
    result = {}
    for locus, (first, second) in alleles.items():
        result[locus] = [set(first.split("/")), set(second.split("/"))]
    return {"id": person_id, "population": "TEST", "alleles": result}


BASE = {
    "A": ("02:01", "03:01"),
    "B": ("07:02", "08:01"),
    "C": ("07:01", "04:01"),
    "DRB1": ("15:01", "04:01"),
    "DQB1": ("02:01", "06:02"),
}


def test_compare_alleles():
    """
    Checks all cases from MATCHING_SPEC.md (section 3).
    """
    assert compare_alleles("02:01", "02:01") == 2
    assert compare_alleles("02:01", "02:06") == 1
    assert compare_alleles("02:01", "03:01") == 0
    assert compare_alleles("15", "15:01") == 1
    assert compare_alleles("15", "15") == 1
    assert compare_alleles("02:01N", "02:01") == 1
    assert compare_alleles("02:01N", "02:01N") == 2
    assert compare_alleles("02:01N", "02:01L") == 1


def test_compare_alleles_symmetric():
    """
    The order of arguments must not matter.
    """
    values = ["02:01", "02:06", "03:01", "15", "15:01", "02:01N"]
    for a in values:
        for b in values:
            assert compare_alleles(a, b) == compare_alleles(b, a)


def test_compare_copies_ambiguous():
    """
    For ambiguous records the minimum over all pairs is used.
    """
    assert compare_copies({"07:01", "07:06"}, {"07:01", "07:02"}) == 1
    assert compare_copies({"07:01"}, {"07:01"}) == 2
    assert compare_copies({"07:01", "08:01"}, {"07:01"}) == 0


def test_compare_locus_order():
    """
    Swapped copies must give the same result.
    """
    recipient = [{"02:01"}, {"03:01"}]
    donor = [{"03:01"}, {"02:06"}]
    assert compare_locus(recipient, donor) == 3
    assert compare_locus(recipient, donor[::-1]) == 3
    assert compare_locus(recipient, recipient) == 4


def test_score_bounds():
    """
    Identical people give 100%, completely different give 0%.
    """
    person = make_person("P1", BASE)
    other = make_person("P2", {locus: ("99:01", "98:01") for locus in BASE})
    for profile in ["general", "kidney", "stem_cells"]:
        weights = get_weights(profile)
        assert score(person, person, weights) == 100
        assert score(person, other, weights) == 0


def test_score_example_from_spec():
    """
    Example from MATCHING_SPEC.md (section 6): loci give 4, 3, 4, 0, 2 points.
    """
    recipient = make_person("R", BASE)
    donor = make_person("D", {
        "A": ("02:01", "03:01"),      # 4
        "B": ("07:02", "08:02"),      # 2 + 1 = 3
        "C": ("04:01", "07:01"),      # 4 (crossed)
        "DRB1": ("01:01", "03:01"),   # 0
        "DQB1": ("02:01", "05:01"),   # 2
    })
    # float arithmetic: 22 / 40 * 100 = 55.00000000000001, so we round
    assert round(score(recipient, donor, get_weights("general")), 6) == 65
    assert round(score(recipient, donor, get_weights("kidney")), 6) == 55


def test_build_compatibility_threshold():
    """
    Only pairs with similarity >= threshold become edges.
    Recipients without edges still appear in the graph.
    """
    recipient = make_person("R1", BASE)
    lonely = make_person("R2", {locus: ("99:01", "98:01") for locus in BASE})
    same = make_person("D1", BASE)
    half = make_person("D2", {**BASE, "A": ("11:01", "12:01"),
                               "B": ("13:01", "14:01")})
    weights = get_weights("general")

    compat = build_compatibility([recipient, lonely], [same, half], weights, 60)
    assert compat == {"R1": {"D1": 100.0, "D2": 60.0}, "R2": {}}

    compat = build_compatibility([recipient], [same, half], weights, 61)
    assert compat == {"R1": {"D1": 100.0}}


if __name__ == "__main__":
    test_compare_alleles()
    test_compare_alleles_symmetric()
    test_compare_copies_ambiguous()
    test_compare_locus_order()
    test_score_bounds()
    test_score_example_from_spec()
    test_build_compatibility_threshold()
    print("All compatibility tests passed")
