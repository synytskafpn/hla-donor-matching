"""
Tests for HLA data preprocessing.
"""

from src.preprocessing import (
    parse_data,
    resolve_duplicates,
    normalize_allele,
    normalize_people,
    validate_people,
    split_people,
    path_0
)


def test_normalize_allele():
    """
    Checks normalization of different HLA allele formats.
    """
    assert normalize_allele("02:01") == {"02:01"}
    assert normalize_allele("02:01:03") == {"02:01"}
    assert normalize_allele("07:01/07:06") == {"07:01", "07:06"}
    assert normalize_allele("32:01:01/32:01:02") == {"32:01"}
    assert normalize_allele("15") == {"15"}
    assert normalize_allele("02:01:01:02N") == {"02:01N"}


def test_preprocessing():
    """
    Checks the complete data preprocessing pipeline.
    """
    people = parse_data(path_0)
    assert len(people) > 0

    unique_people = resolve_duplicates(people)
    normalized_people = normalize_people(unique_people)

    assert len(unique_people) == len(normalized_people)

    validate_people(normalized_people)


def test_split_people():
    """
    Checks group sizes, disjointness and reproducibility.
    """
    people = parse_data(path_0)
    people = resolve_duplicates(people)
    people = normalize_people(people)

    recipients, donors = split_people(people, 300, 42)

    assert len(recipients) == 300
    assert len(recipients) + len(donors) == len(people)
    assert len(recipients) <= len(donors)

    recipient_ids = set()
    donor_ids = set()

    for person in recipients:
        recipient_ids.add(person["id"])

    for person in donors:
        donor_ids.add(person["id"])

    assert recipient_ids.intersection(donor_ids) == set()

    assert split_people(people, 300, 42) == (recipients, donors)


if __name__ == "__main__":
    test_normalize_allele()
    test_preprocessing()
    test_split_people()

    print("All preprocessing tests passed")
