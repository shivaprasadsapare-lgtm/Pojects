import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from nozzle_plate import NozzlePlateConfig, calculate_dimensions


def test_vba_default_values():
    """Test with default VBA values from UserForm_Initialize"""
    print("=" * 60)
    print("Testing VBA Default Values")
    print("=" * 60)

    config = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=54,
        nozzle_count_passage2=49,
        nozzle_count_passage3=54
    )

    print(f"\nInput Values (mm):")
    print(f"  NH (Nozzle Height):     {config.nozzle_height}")
    print(f"  P  (Pitch Circle):      {config.pitch_circle}")
    print(f"  ST (Sheet Thickness):   {config.sheet_thickness}")
    print(f"  NP (Nozzle Passage):    {config.nozzle_passage}")
    print(f"  BH (Base Height):       {config.base_height}")
    print(f"  N1 (Passage 1 Count):   {config.nozzle_count_passage1}")
    print(f"  N2 (Passage 2 Count):   {config.nozzle_count_passage2}")
    print(f"  N3 (Passage 3 Count):   {config.nozzle_count_passage3}")

    valid, error = config.validate()
    print(f"\nConfiguration valid: {valid}")
    if error:
        print(f"  Error: {error}")

    calc = calculate_dimensions(config)

    print(f"\nCalculated Values (meters):")
    print(f"  P (Adjusted):           {calc.pitch_adjusted:.6f}")
    print(f"  P1 (Inner):             {calc.pitch_inner:.6f}")
    print(f"  P3 (Outer):             {calc.pitch_outer:.6f}")
    print(f"  S1 (Spacer Angle 1):    {calc.spacer_angle_1:.6f}")
    print(f"  S2 (Spacer Angle 2):    {calc.spacer_angle_2:.6f}")
    print(f"  S3 (Spacer Angle 3):    {calc.spacer_angle_3:.6f}")

    nh_m = config.nozzle_height / 1000
    p_base_m = config.pitch_circle / 1000
    st_m = config.sheet_thickness / 1000
    np_m = config.nozzle_passage / 1000
    bh_m = config.base_height / 1000

    print(f"\nManual VBA Calculation Verification:")
    p_calc = p_base_m + bh_m
    p1_calc = p_calc - nh_m - (2 * st_m)
    p3_calc = p_calc + nh_m + (2 * st_m)
    s1_calc = 1.23918 - (2 * np_m * config.nozzle_count_passage1 / p_calc)
    s2_calc = 0.855211 - (2 * np_m * config.nozzle_count_passage2 / p_calc)
    s3_calc = 0.942478 - (2 * np_m * config.nozzle_count_passage3 / p_calc)

    print(f"  P (Expected):           {p_calc:.6f}")
    print(f"  P1 (Expected):          {p1_calc:.6f}")
    print(f"  P3 (Expected):          {p3_calc:.6f}")
    print(f"  S1 (Expected):          {s1_calc:.6f}")
    print(f"  S2 (Expected):          {s2_calc:.6f}")
    print(f"  S3 (Expected):          {s3_calc:.6f}")

    print(f"\nVerification (Difference should be ~0):")
    print(f"  P  diff: {abs(calc.pitch_adjusted - p_calc):.10f}")
    print(f"  P1 diff: {abs(calc.pitch_inner - p1_calc):.10f}")
    print(f"  P3 diff: {abs(calc.pitch_outer - p3_calc):.10f}")
    print(f"  S1 diff: {abs(calc.spacer_angle_1 - s1_calc):.10f}")
    print(f"  S2 diff: {abs(calc.spacer_angle_2 - s2_calc):.10f}")
    print(f"  S3 diff: {abs(calc.spacer_angle_3 - s3_calc):.10f}")

    all_match = (
        abs(calc.pitch_adjusted - p_calc) < 1e-9 and
        abs(calc.pitch_inner - p1_calc) < 1e-9 and
        abs(calc.pitch_outer - p3_calc) < 1e-9 and
        abs(calc.spacer_angle_1 - s1_calc) < 1e-9 and
        abs(calc.spacer_angle_2 - s2_calc) < 1e-9 and
        abs(calc.spacer_angle_3 - s3_calc) < 1e-9
    )

    print(f"\n{'[PASS]' if all_match else '[FAIL]'} All calculations match VBA: {all_match}")
    return all_match


def test_json_roundtrip():
    """Test JSON serialization and deserialization"""
    print("\n" + "=" * 60)
    print("Testing JSON Roundtrip")
    print("=" * 60)

    config1 = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=54,
        nozzle_count_passage2=49,
        nozzle_count_passage3=54,
        assembly_path="test_assembly.SLDASM",
        drawing_path="test_drawing.SLDDRW"
    )

    test_file = Path(__file__).parent / "test_config.json"
    config1.to_json(str(test_file))
    print(f"Saved config to: {test_file}")

    config2 = NozzlePlateConfig.from_json(str(test_file))
    print(f"Loaded config from: {test_file}")

    match = (
        config1.nozzle_height == config2.nozzle_height and
        config1.pitch_circle == config2.pitch_circle and
        config1.sheet_thickness == config2.sheet_thickness and
        config1.assembly_path == config2.assembly_path
    )

    print(f"\n{'[PASS]' if match else '[FAIL]'} JSON roundtrip successful: {match}")

    test_file.unlink()
    print(f"Cleaned up test file: {test_file}")

    return match


def test_validation():
    """Test configuration validation"""
    print("\n" + "=" * 60)
    print("Testing Configuration Validation")
    print("=" * 60)

    valid_config = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=54,
        nozzle_count_passage2=49,
        nozzle_count_passage3=54
    )

    valid, error = valid_config.validate()
    print(f"Valid config: {valid} (Expected: True)")

    invalid_config = NozzlePlateConfig(
        nozzle_height=33,
        pitch_circle=650,
        sheet_thickness=4,
        nozzle_passage=40,
        base_height=36.5,
        nozzle_count_passage1=0,
        nozzle_count_passage2=49,
        nozzle_count_passage3=54
    )

    valid2, error2 = invalid_config.validate()
    print(f"Invalid config: {not valid2}, Error: '{error2}' (Expected: False)")

    test_pass = valid and not valid2 and error2 is not None
    print(f"\n{'[PASS]' if test_pass else '[FAIL]'} Validation test: {test_pass}")

    return test_pass


def test_dict_creation():
    """Test creation from dictionary (AI agent use case)"""
    print("\n" + "=" * 60)
    print("Testing Dictionary Creation (AI Agent Use Case)")
    print("=" * 60)

    ai_data = {
        "nozzle_height": 33,
        "pitch_circle": 650,
        "sheet_thickness": 4,
        "nozzle_passage": 40,
        "base_height": 36.5,
        "nozzle_count_passage1": 54,
        "nozzle_count_passage2": 49,
        "nozzle_count_passage3": 54,
        "extra_field_ignored": "This should be ignored"
    }

    config = NozzlePlateConfig.from_dict(ai_data)
    print("Created config from dictionary (with extra field)")
    print(f"  Nozzle Height: {config.nozzle_height}")
    print(f"  Pitch Circle: {config.pitch_circle}")

    match = (
        config.nozzle_height == 33 and
        config.pitch_circle == 650 and
        not hasattr(config, 'extra_field_ignored')
    )

    print(f"\n{'[PASS]' if match else '[FAIL]'} Dict creation successful: {match}")
    return match


if __name__ == "__main__":
    print("\nRunning Nozzle Plate API Tests")
    print("=" * 60)

    results = []

    results.append(("VBA Calculation Verification", test_vba_default_values()))
    results.append(("JSON Roundtrip", test_json_roundtrip()))
    results.append(("Validation", test_validation()))
    results.append(("Dictionary Creation", test_dict_creation()))

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status}: {name}")

    all_passed = all(result[1] for result in results)
    print("\n" + "=" * 60)
    print(f"Overall: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
    print("=" * 60)
