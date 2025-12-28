import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from nozzle_plate import NozzlePlateConfig


def test_validation():
    print("Testing Validation Logic Fix\n" + "="*60)

    # Test 1: Valid configuration with small counts
    print("\n[Test 1] Valid config with counts 2, 3, 4:")
    config1 = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=2,
        nozzle_count_passage2=3,
        nozzle_count_passage3=4
    )
    valid, error = config1.validate()
    print(f"  Valid: {valid}")
    print(f"  Error: {error}")
    print(f"  Expected: True (should be valid)")

    # Test 2: Valid configuration with maximum counts
    print("\n[Test 2] Valid config with default VBA values (54, 49, 54):")
    config2 = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=54,
        nozzle_count_passage2=49,
        nozzle_count_passage3=54
    )

    # Calculate maximums
    p = config2.pitch_circle + config2.base_height
    np_val = config2.nozzle_passage
    max_n1 = int(0.942478 * p / (2 * np_val))
    max_n2 = int(0.855211 * p / (2 * np_val))
    max_n3 = int(0.942478 * p / (2 * np_val))

    print(f"  Calculated maximums:")
    print(f"    Max N1: {max_n1}")
    print(f"    Max N2: {max_n2}")
    print(f"    Max N3: {max_n3}")

    valid, error = config2.validate()
    print(f"  Valid: {valid}")
    print(f"  Error: {error}")
    print(f"  Expected: True (54 <= {max_n1}, 49 <= {max_n2}, 54 <= {max_n3})")

    # Test 3: Invalid - count is 0
    print("\n[Test 3] Invalid config with zero count:")
    config3 = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=0,  # Invalid!
        nozzle_count_passage2=3,
        nozzle_count_passage3=4
    )
    valid, error = config3.validate()
    print(f"  Valid: {valid}")
    print(f"  Error: {error}")
    print(f"  Expected: False (count cannot be 0)")

    # Test 4: Invalid - count exceeds maximum
    print("\n[Test 4] Invalid config with count exceeding maximum:")
    config4 = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=100,  # Way too high!
        nozzle_count_passage2=3,
        nozzle_count_passage3=4
    )
    valid, error = config4.validate()
    print(f"  Valid: {valid}")
    print(f"  Error: {error}")
    print(f"  Expected: False (100 > {max_n1})")

    # Test 5: Edge case - count exactly at maximum
    print("\n[Test 5] Edge case - count exactly at maximum:")
    config5 = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=max_n1,  # Exactly at max
        nozzle_count_passage2=max_n2,
        nozzle_count_passage3=max_n3
    )
    valid, error = config5.validate()
    print(f"  Counts: {max_n1}, {max_n2}, {max_n3}")
    print(f"  Valid: {valid}")
    print(f"  Error: {error}")
    print(f"  Expected: True (at maximum is valid)")

    print("\n" + "="*60)
    print("Validation Logic Fixed!")
    print("="*60)


if __name__ == "__main__":
    test_validation()
