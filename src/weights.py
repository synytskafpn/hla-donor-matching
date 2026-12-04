"""
HLA locus weight profiles for donor-recipient matching.
"""
import math
LOCI = ("A", "B", "C", "DRB1", "DQB1")
WEIGHT_PROFILES = {
    "general": {
        "A": 1,
        "B": 1,
        "C": 1,
        "DRB1": 1,
        "DQB1": 1
    },
    "kidney": {
        "A": 2,
        "B": 2,
        "C": 1,
        "DRB1": 3,
        "DQB1": 2
    },
    "heart": {
        "A": 1,
        "B": 1,
        "C": 1,
        "DRB1": 2,
        "DQB1": 1
    },
    "lung": {
        "A": 1,
        "B": 1,
        "C": 1,
        "DRB1": 2,
        "DQB1": 1
    },
    "stem_cells": {
        "A": 3,
        "B": 3,
        "C": 3,
        "DRB1": 3,
        "DQB1": 2
    }
}


def get_weights(profile: str = "general") -> dict:
    """
    Returns a copy of the selected weigth profile.
    """
    if profile not in WEIGHT_PROFILES:
        raise ValueError(f"Unknown profile: {profile}")
    return WEIGHT_PROFILES[profile].copy()


def validate_weights(weights: dict) -> None:
    """
    Validates HLA locus weights
    """
    if set(weights) != set(LOCI):
        raise ValueError("Invalid loci in weights")
    for weight in weights.values():
        if type(weight) not in (int, float):
            raise ValueError("Weights must be numeric")
        if not math.isfinite(weight) or weight < 0:
            raise ValueError("Weights must be finite and non-negative")
    if sum(weights.values()) == 0:
        raise ValueError("At least one weight must be positive")
    
