from dataclasses import dataclass
from .config import NozzlePlateConfig
import math


@dataclass
class CalculatedValues:
    pitch_adjusted: float
    pitch_inner: float
    pitch_outer: float
    spacer_angle_1: float
    spacer_angle_2: float
    spacer_angle_3: float
    nozzle_diameter: float
    inner_shroud_diameter: float
    outer_shroud_diameter: float
    # New fields for dynamic distribution
    passage1_total_arc: float = 0.0
    passage2_total_arc: float = 0.0
    passage3_total_arc: float = 0.0
    nozzle_arc_1: float = 0.0
    nozzle_arc_2: float = 0.0
    nozzle_arc_3: float = 0.0
    total_coverage_angle: float = 0.0
    gap_angle: float = 0.0


def convert_mm_to_meters(value_mm: float) -> float:
    return value_mm / 1000


def calculate_dimensions(config: NozzlePlateConfig) -> CalculatedValues:
    nh = convert_mm_to_meters(config.nozzle_height)
    p_base = convert_mm_to_meters(config.pitch_circle)
    st = convert_mm_to_meters(config.sheet_thickness)
    np_val = convert_mm_to_meters(config.nozzle_passage)
    bh = convert_mm_to_meters(config.base_height)

    p_adjusted = p_base + bh
    p_inner = p_adjusted - nh - (2 * st)
    p_outer = p_adjusted + nh + (2 * st)

    nozzle_d = p_adjusted / 2
    inner_shroud_d = p_inner
    outer_shroud_d = p_outer

    # Calculate nozzle arcs (same for both modes)
    nozzle_arc_1 = 2 * np_val * config.nozzle_count_passage1 / p_adjusted
    nozzle_arc_2 = 2 * np_val * config.nozzle_count_passage2 / p_adjusted
    nozzle_arc_3 = 2 * np_val * config.nozzle_count_passage3 / p_adjusted

    if config.use_legacy_mode:
        # Original VBA logic with hardcoded arcs
        s1 = 1.23918 - (2 * np_val * config.nozzle_count_passage1 / p_adjusted)
        s2 = 0.855211 - (2 * np_val * config.nozzle_count_passage2 / p_adjusted)
        s3 = 0.942478 - (2 * np_val * config.nozzle_count_passage3 / p_adjusted)

        passage1_total = 1.23918
        passage2_total = 0.855211
        passage3_total = 0.942478
        total_coverage = passage1_total + passage2_total + passage3_total
        gap_angle = 2 * math.pi - total_coverage

    else:
        # Dynamic distribution mode
        # Determine available arc based on plate type
        if config.plate_type == "half":
            available_circle = math.pi  # 180 degrees for half plate
        else:  # "full"
            available_circle = 2 * math.pi  # 360 degrees for full plate

        # Calculate required arc for each chamber (nozzles + minimum spacer)
        chamber1_required = nozzle_arc_1 + config.min_spacer_angle
        chamber2_required = nozzle_arc_2 + config.min_spacer_angle
        chamber3_required = nozzle_arc_3 + config.min_spacer_angle

        total_required = chamber1_required + chamber2_required + chamber3_required
        total_gaps = 3 * config.gap_between_passages

        if config.distribution_mode == "even":
            # Distribute remaining space evenly across all chambers
            remaining = available_circle - total_required - total_gaps
            extra_per_chamber = remaining / 3

            passage1_total = chamber1_required + extra_per_chamber
            passage2_total = chamber2_required + extra_per_chamber
            passage3_total = chamber3_required + extra_per_chamber

        elif config.distribution_mode == "proportional":
            # Scale each chamber proportionally to fill the circle
            usable_arc = available_circle - total_gaps
            if total_required > 0:
                scale_factor = usable_arc / total_required
                passage1_total = chamber1_required * scale_factor
                passage2_total = chamber2_required * scale_factor
                passage3_total = chamber3_required * scale_factor
            else:
                # Fallback if no nozzles
                passage1_total = usable_arc / 3
                passage2_total = usable_arc / 3
                passage3_total = usable_arc / 3

        else:
            # Default to even distribution
            remaining = available_circle - total_required - total_gaps
            extra_per_chamber = remaining / 3

            passage1_total = chamber1_required + extra_per_chamber
            passage2_total = chamber2_required + extra_per_chamber
            passage3_total = chamber3_required + extra_per_chamber

        # Calculate spacers (what's left after nozzles in each chamber)
        s1 = passage1_total - nozzle_arc_1
        s2 = passage2_total - nozzle_arc_2
        s3 = passage3_total - nozzle_arc_3

        total_coverage = passage1_total + passage2_total + passage3_total + total_gaps
        gap_angle = available_circle - total_coverage

    return CalculatedValues(
        pitch_adjusted=p_adjusted,
        pitch_inner=p_inner,
        pitch_outer=p_outer,
        spacer_angle_1=s1,
        spacer_angle_2=s2,
        spacer_angle_3=s3,
        nozzle_diameter=nozzle_d,
        inner_shroud_diameter=inner_shroud_d,
        outer_shroud_diameter=outer_shroud_d,
        passage1_total_arc=passage1_total if not config.use_legacy_mode else 1.23918,
        passage2_total_arc=passage2_total if not config.use_legacy_mode else 0.855211,
        passage3_total_arc=passage3_total if not config.use_legacy_mode else 0.942478,
        nozzle_arc_1=nozzle_arc_1,
        nozzle_arc_2=nozzle_arc_2,
        nozzle_arc_3=nozzle_arc_3,
        total_coverage_angle=total_coverage,
        gap_angle=gap_angle
    )


def calculate_max_nozzles_passage1(pitch: float, nozzle_passage: float) -> int:
    return int(0.942478 * pitch / (2 * nozzle_passage))


def calculate_max_nozzles_passage2(pitch: float, nozzle_passage: float) -> int:
    return int(0.855211 * pitch / (2 * nozzle_passage))


def calculate_max_nozzles_passage3(pitch: float, nozzle_passage: float) -> int:
    return int(0.942478 * pitch / (2 * nozzle_passage))


def calculate_arc_nozzles(pitch: float, arc_angle: float, nozzle_passage: float) -> int:
    return int(3.14159 * pitch * arc_angle / (100 * nozzle_passage))


def calculate_arc_range(pitch: float, nozzle_count: int, nozzle_passage: float) -> tuple[int, int]:
    if pitch == 0:
        return 0, 0
    arc = nozzle_count * nozzle_passage / pitch * 100
    lower = int(arc - 0.5)
    upper = int(arc + 0.5)
    return lower, upper


def calculate_area_mm(nozzle_height: float, td: float, nozzle_count: int) -> float:
    return nozzle_height * td * nozzle_count


def calculate_area_inch(area_mm: float) -> float:
    return area_mm * 0.00155


def calculate_nozzle_count_limits(
    pitch_circle: float,
    base_height: float,
    nozzle_passage: float,
    use_legacy_mode: bool = True,
    plate_type: str = "half",
    min_spacer_angle: float = 0.1,
    gap_between_passages: float = 0.2
) -> dict:
    """
    Calculate min/max nozzle counts for each passage based on geometry.

    Args:
        pitch_circle: Pitch circle diameter (mm)
        base_height: Base height (mm)
        nozzle_passage: Nozzle passage width (mm)
        use_legacy_mode: True for VBA constraints, False for dynamic mode
        plate_type: "half" for 180° half-plate, "full" for 360° full-plate
        min_spacer_angle: Minimum spacer angle in radians (dynamic mode only)
        gap_between_passages: Gap between passages in radians (dynamic mode only)

    Returns:
        Dictionary with min/max limits for each passage
    """
    # Convert all to meters for calculation
    p_adjusted = (pitch_circle + base_height) / 1000
    np_val = nozzle_passage / 1000

    if use_legacy_mode:
        # Legacy VBA mode - hardcoded arc limits
        max_n1 = int(0.942478 * p_adjusted / (2 * np_val))
        max_n2 = int(0.855211 * p_adjusted / (2 * np_val))
        max_n3 = int(0.942478 * p_adjusted / (2 * np_val))

        return {
            "mode": "legacy",
            "passage1": {"min": 1, "max": max_n1},
            "passage2": {"min": 1, "max": max_n2},
            "passage3": {"min": 1, "max": max_n3},
            "total_max": max_n1 + max_n2 + max_n3
        }
    else:
        # Dynamic mode - distribute across available arc
        if plate_type == "half":
            available_circle = math.pi  # 180 degrees for half plate
        else:  # "full"
            available_circle = 2 * math.pi  # 360 degrees for full plate

        # Available arc after accounting for gaps and minimum spacers
        total_gaps = 3 * gap_between_passages
        total_min_spacers = 3 * min_spacer_angle
        available_for_nozzles = available_circle - total_gaps - total_min_spacers

        # Maximum total nozzles that can fit
        max_total_nozzles = int(available_for_nozzles * p_adjusted / (2 * np_val))

        # For individual passages, assume roughly equal distribution
        # Each passage can use up to 1/3 of available arc
        max_per_passage = int((available_for_nozzles / 3) * p_adjusted / (2 * np_val))

        # More accurate: if one passage uses max, what's left for others?
        # Conservative estimate: max per passage shouldn't exceed what allows
        # minimum 1 nozzle in other passages
        arc_per_nozzle = 2 * np_val / p_adjusted
        arc_for_two_passages = 2 * (arc_per_nozzle + min_spacer_angle)
        max_conservative = int((available_for_nozzles - arc_for_two_passages) * p_adjusted / (2 * np_val))

        return {
            "mode": "dynamic",
            "plate_type": plate_type,
            "available_degrees": math.degrees(available_circle),
            "passage1": {"min": 1, "max": max_per_passage},
            "passage2": {"min": 1, "max": max_per_passage},
            "passage3": {"min": 1, "max": max_per_passage},
            "total_max": max_total_nozzles,
            "recommended_max_per_passage": max_conservative,
            "arc_per_nozzle_deg": math.degrees(arc_per_nozzle),
            "available_arc_deg": math.degrees(available_for_nozzles)
        }


def get_nozzle_count_recommendations(
    pitch_circle: float,
    base_height: float,
    nozzle_passage: float,
    use_legacy_mode: bool = True,
    min_spacer_angle: float = 0.1,
    gap_between_passages: float = 0.2
) -> str:
    """
    Get human-readable recommendations for nozzle counts.

    Returns formatted string with recommendations.
    """
    limits = calculate_nozzle_count_limits(
        pitch_circle, base_height, nozzle_passage,
        use_legacy_mode, min_spacer_angle, gap_between_passages
    )

    adjusted_pitch_mm = pitch_circle + base_height

    if limits["mode"] == "legacy":
        return f"""
LEGACY MODE - Nozzle Count Limits:
===================================
Nozzle Passage Width: {nozzle_passage} mm
Pitch Circle: {pitch_circle} mm (adjusted: {adjusted_pitch_mm} mm)

Passage 1: min={limits['passage1']['min']}, max={limits['passage1']['max']}
Passage 2: min={limits['passage2']['min']}, max={limits['passage2']['max']}
Passage 3: min={limits['passage3']['min']}, max={limits['passage3']['max']}

Total Maximum: {limits['total_max']} nozzles
Note: Legacy mode has 186° gap in center (original VBA design)
"""
    else:
        return f"""
DYNAMIC MODE - Nozzle Count Limits:
====================================
Nozzle Passage Width: {nozzle_passage} mm
Pitch Circle: {pitch_circle} mm (adjusted: {adjusted_pitch_mm} mm)
Min Spacer Angle: {math.degrees(min_spacer_angle):.1f}°
Gap Between Passages: {math.degrees(gap_between_passages):.1f}°

Available Arc for Nozzles: {limits['available_arc_deg']:.1f}°
Arc per Nozzle: {limits['arc_per_nozzle_deg']:.1f}°

Passage 1: min={limits['passage1']['min']}, max={limits['passage1']['max']}
Passage 2: min={limits['passage2']['min']}, max={limits['passage2']['max']}
Passage 3: min={limits['passage3']['min']}, max={limits['passage3']['max']}

Total Maximum: {limits['total_max']} nozzles (distributed across all passages)
Recommended Max per Passage: {limits['recommended_max_per_passage']} (ensures space for others)

Note: Dynamic mode eliminates the center gap by distributing around full 360°
"""
