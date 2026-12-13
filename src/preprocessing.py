"""
Module for reading file and preprocessing data
"""
import random
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "20140702_hla_diversity.txt"

def parse_data(path: Path) -> list[dict]:
    """
    Turns data from file into list of people
    """
    people_list = []
    with open(path, 'r', encoding="utf-8") as file:
        next(file)
        for line in file:
            if not line.strip():
                continue
            line = line.replace('"', "")
            values = line.split()
            if len(values) != 12:
                continue
            people_list.append({"id": values[0],
                                "population": values[1],
                                "alleles": {
                                    "A": [values[2], values[3]],
                                    "B": [values[4], values[5]],
                                    "C": [values[6], values[7]],
                                    "DRB1": [values[8], values[9]],
                                    "DQB1": [values[10], values[11]]}
                                    })
    return people_list


def is_complete(person: dict) -> bool:
    """
    Checks alleles for completion
    """
    for alleles in person["alleles"].values():
        for allel in alleles:
            if allel == "0000":
                return False
    return True


def resolve_duplicates(people: list[dict]) -> list[dict]:
    """
    Resolves records with duplicated ids (same person)
    """
    grouped = {}
    for person in people:
        person_id = person["id"]
        if person_id not in grouped:
            grouped[person_id] = []
        grouped[person_id].append(person)
    unique_people = []
    for records in grouped.values():
        if len(records) == 1:
            if is_complete(records[0]):
                unique_people.append(records[0])
        else:
            complete_records = []
            for record in records:
                if is_complete(record):
                    complete_records.append(record)
            if len(complete_records) == 1:
                unique_people.append(complete_records[0])
            elif len(complete_records) > 1:
                identical = True
                for record in complete_records:
                    if record != complete_records[0]:
                        identical = False
                        break
                if identical:
                    unique_people.append(complete_records[0])
    return unique_people


def normalize_allele(allele: str) -> set[str]:
    """
    Normalizes an HLA allele entry.
    Low-resolution records like "14XX" keep only the first field.

    >>> normalize_allele("02:01:01:02N")
    {'02:01N'}
    >>> normalize_allele("14XX")
    {'14'}
    """
    normalized = set()
    for var in allele.split("/"):
        if var.endswith("XX"):
            normalized.add(var[:-2])
            continue
        suffix = ""
        if var[-1].isalpha():
            suffix = var[-1]
            var = var[:-1]
        fields = var.split(":")
        result = ":".join(fields[:2]) + suffix
        normalized.add(result)
    return normalized


def normalize_people(people: list[dict]) -> list[dict]:
    """
    Normalizes HLA alleles for every person
    """
    normalized_people = []
    for person in people:
        normalized_alleles = {}
        for locus, alleles in person["alleles"].items():
            normalized_alleles[locus] = []
            for allele in alleles:
                normalized_alleles[locus].append(normalize_allele(allele))
        normalized_people.append({
            "id": person["id"],
            "population": person["population"],
            "alleles": normalized_alleles
        })
    return normalized_people


def split_people(
        people: list[dict],
        recipient_count: int = 300,
        seed: int = 42
) -> tuple[list[dict], list[dict]]:
    """
    Randomly splits people into disjoint recipient and donor groups.
    """
    if not 1 <= recipient_count <= len(people) // 2:
        raise ValueError("Invalid recipient count")
    shuffled = people.copy()
    rng = random.Random(seed)
    rng.shuffle(shuffled)
    recipients = shuffled[:recipient_count]
    donors = shuffled[recipient_count:]
    return (recipients, donors)


def load_people(path: Path = DATA_PATH) -> list[dict]:
    """
    Full pipeline: reads, cleans, normalizes and validates people.
    """
    people = parse_data(path)
    people = resolve_duplicates(people)
    people = normalize_people(people)
    validate_people(people)
    return people


def validate_people(people: list[dict]) -> None:
    """
    Validates the structure of normalized HLA data.
    """
    required_loci = {"A", "B", "C", "DRB1", "DQB1"}
    seen_ids = set()
    for person in people:
        person_id = person["id"]
        if person_id in seen_ids:
            raise ValueError(f"Duplicate ID: {person_id}")
        seen_ids.add(person_id)
        if set(person["alleles"]) != required_loci:
            raise ValueError(f"Invalid loci: {person_id}")
        for locus, alleles in person["alleles"].items():
            if len(alleles) != 2:
                raise ValueError(f"Invalid allele count: {person_id}, {locus}")
            for allele in alleles:
                if not isinstance(allele, set):
                    raise ValueError("Expected a set of variants")
                if not allele or "0000" in allele or "" in allele:
                    raise ValueError(f"Invalid allele: {person_id}, {locus}")


if __name__ == "__main__":
    people_0 = parse_data(DATA_PATH)
    unique_people_0 = resolve_duplicates(people_0)
    normalized_people_0 = normalize_people(unique_people_0)
    validate_people(normalized_people_0)
    recipients_0, donors_0 = split_people(normalized_people_0)
    print("Validation passed")
    print("Original records:", len(people_0))
    print("Cleaned records:", len(unique_people_0))
    print("Recipients:" , len(recipients_0))
    print("Donors:", len(donors_0))
