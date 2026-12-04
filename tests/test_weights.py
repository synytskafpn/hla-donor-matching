"""
Tests for HLA locus weight profiles.
"""
from src.weights import get_weights, validate_weights


def test_profiles():
    """
    testing
    """
    for profile in ["general", "kidney", "heart",
                    "lung", "stem_cells"]:
        weights = get_weights(profile)
        validate_weights(weights)


def test_profile_copy():
    """
    Checks that modifying returned weights does not
    change the original weight profile.
    """
    weights = get_weights("general")
    weights["A"] = 100

    assert get_weights("general")["A"] == 1


if __name__ == "__main__":
    test_profiles()
    test_profile_copy()
    print("All weight tests passed")
